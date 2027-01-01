#!/usr/bin/env python3
"""Prepare and mask Pi.Alert configuration files without executing them."""
from __future__ import print_function

import argparse
import ast
import json
import os
import re
import sys

from config_validation import (
    DEPRECATED_KEYS,
    MASKED_SECRET_KEYS,
    MAX_CONFIG_BYTES,
    OPTIONAL_DEFAULTS,
    RAW_PASSWORD_KEYS,
    ConfigValidationError,
    build_arpscan_arguments,
    load_pialert_config_source,
    parse_config_source,
    raw_password_mode,
    config_source_lines,
    config_value_literal,
    validate_loaded_config,
)


def read_source(path):
    try:
        with open(path, 'rb') as handle:
            data = handle.read(MAX_CONFIG_BYTES + 1)
    except OSError as exc:
        raise ConfigValidationError('configuration file is not readable') from exc
    if len(data) > MAX_CONFIG_BYTES:
        raise ConfigValidationError('configuration file is too large')
    try:
        return data.decode('utf-8')
    except UnicodeDecodeError as exc:
        raise ConfigValidationError('configuration file is not valid UTF-8') from exc


def _assignment_nodes(source, path='<configuration>'):
    tree = parse_config_source(source, path)
    result = {}
    for statement in tree.body:
        if (isinstance(statement, ast.Assign) and len(statement.targets) == 1 and
                isinstance(statement.targets[0], ast.Name)):
            result[statement.targets[0].id] = statement
    return result


def _byte_line_offsets(source):
    offsets = []
    total = 0
    for line in config_source_lines(source):
        offsets.append(total)
        total += len(line.encode('utf-8'))
    if not offsets or source.endswith(('\n', '\r')):
        offsets.append(total)
    return offsets


def _node_byte_span(source, node):
    offsets = _byte_line_offsets(source)
    try:
        start = offsets[node.lineno - 1] + node.col_offset
        end = offsets[node.end_lineno - 1] + node.end_col_offset
    except (AttributeError, IndexError) as exc:
        raise ConfigValidationError('configuration location is invalid') from exc
    return start, end


def _replace_byte_spans(source, replacements):
    data = source.encode('utf-8')
    last_start = len(data) + 1
    for start, end, replacement in sorted(replacements, reverse=True):
        if start < 0 or end < start or end > len(data) or end > last_start:
            raise ConfigValidationError('configuration replacements overlap')
        data = data[:start] + replacement.encode('utf-8') + data[end:]
        last_start = start
    if len(data) > MAX_CONFIG_BYTES:
        raise ConfigValidationError('configuration file is too large')
    return data.decode('utf-8')


def _standalone_statement_line_span(source, statement):
    """Return complete byte-aligned lines for a standalone assignment."""
    lines = config_source_lines(source)
    try:
        first_line = lines[statement.lineno - 1]
        last_line = lines[statement.end_lineno - 1]
    except (AttributeError, IndexError) as exc:
        raise ConfigValidationError('configuration location is invalid') from exc

    first_prefix = first_line.encode('utf-8')[:statement.col_offset].decode('utf-8')
    last_suffix = last_line.encode('utf-8')[statement.end_col_offset:].decode('utf-8')
    if first_prefix.strip() or (last_suffix.strip() and
                                not last_suffix.lstrip().startswith('#')):
        raise ConfigValidationError(
            '%s assignments must use separate lines' % statement.targets[0].id)

    offsets = _byte_line_offsets(source)
    start = offsets[statement.lineno - 1]
    try:
        end = offsets[statement.end_lineno]
    except IndexError:
        end = len(source.encode('utf-8'))
    return start, end


def normalize_editor_scan_subnets(source, path='<editor>'):
    """Keep only the last valid submitted SCAN_SUBNETS assignment.

    This is intentionally an editor-only compatibility rule. The normal
    configuration loader remains strict and rejects duplicate assignments.
    """
    tree = parse_config_source(source, path)

    assignments = []
    for statement in tree.body:
        if (isinstance(statement, ast.Assign) and len(statement.targets) == 1 and
                isinstance(statement.targets[0], ast.Name) and
                statement.targets[0].id == 'SCAN_SUBNETS'):
            assignments.append(statement)

    if len(assignments) <= 1:
        return source, 0

    last_valid = None
    for statement in assignments:
        try:
            value = ast.literal_eval(statement.value)
            build_arpscan_arguments(value)
        except (ConfigValidationError, TypeError, ValueError):
            continue
        last_valid = statement

    if last_valid is None:
        raise ConfigValidationError(
            'SCAN_SUBNETS has no valid submitted assignment')

    replacements = []
    spans = []
    for statement in assignments:
        span = _standalone_statement_line_span(source, statement)
        if any(span[0] < existing[1] and span[1] > existing[0]
               for existing in spans):
            raise ConfigValidationError(
                'duplicate SCAN_SUBNETS assignments must use separate lines')
        spans.append(span)
        if statement is not last_valid:
            replacements.append((span[0], span[1], ''))

    return _replace_byte_spans(source, replacements), len(replacements)


def _editor_values(source, path='<configuration>'):
    values = load_pialert_config_source(source, path, validate=False)
    nodes = _assignment_nodes(source, path)
    return values, nodes


def mask_secret(value):
    if not isinstance(value, str) or value == '':
        return value
    if len(value) <= 2:
        return '*' * len(value)
    return value[0] + ('*' * (len(value) - 2)) + value[-1]


def convert_passwords_to_raw(source, path='<configuration>'):
    """Convert decoded legacy passwords once, preserving values and comments."""
    if raw_password_mode(source):
        return source
    values, nodes = _editor_values(source, path)
    lines = config_source_lines(source)
    offsets = _byte_line_offsets(source)
    replacements = []
    newline = '\r\n' if '\r\n' in source else '\n'
    for key in RAW_PASSWORD_KEYS:
        if key not in nodes:
            continue
        node = nodes[key]
        first = lines[node.lineno - 1]
        last = lines[node.end_lineno - 1]
        before = first.encode('utf-8')[:node.col_offset].decode('utf-8')
        after = last.encode('utf-8')[node.end_col_offset:].decode('utf-8')
        if before.strip() or (after.strip() and not after.lstrip().startswith('#')):
            raise ConfigValidationError('%s must use a separate line for password migration' % key)
        ending = '\r\n' if last.endswith('\r\n') else '\n' if last.endswith('\n') else ''
        comment = after.strip()
        prefix = first.partition('=')[0] + '='
        replacement = ((before + comment + newline) if comment else '')
        wrapped = first.partition('=')[2].startswith(" '")
        replacement += prefix + config_value_literal(key, values[key], True, wrapped) + ending
        start = offsets[node.lineno - 1]
        end = offsets[node.end_lineno] if node.end_lineno < len(offsets) else len(source.encode('utf-8'))
        replacements.append((start, end, replacement))
    if 'CONFIG_PASSWORDS_RAW' in nodes:
        start, end = _node_byte_span(source, nodes['CONFIG_PASSWORDS_RAW'].value)
        replacements.append((start, end, 'True'))
    converted = _replace_byte_spans(source, replacements)
    if 'CONFIG_PASSWORDS_RAW' not in nodes:
        converted = 'CONFIG_PASSWORDS_RAW = True' + newline + converted
    converted = ("# Service passwords: use KEY=password or KEY = 'password' without escaping." + newline +
                 "# Only the single space and outer quotes in the second form are removed." + newline + converted)
    # Never install a conversion that changes any decoded credential or setting.
    converted_values = load_pialert_config_source(converted, path, validate=False)
    expected = dict(values, CONFIG_PASSWORDS_RAW=True)
    if converted_values != expected:
        raise ConfigValidationError('password migration changed configuration values')
    return converted


def mask_config_source(source, path='<configuration>'):
    source = convert_passwords_to_raw(source, path)
    values, nodes = _editor_values(source, path)
    replacements = []
    for key in MASKED_SECRET_KEYS:
        value = values.get(key)
        if not isinstance(value, str) or value == '' or key not in nodes:
            continue
        start, end = _node_byte_span(source, nodes[key].value)
        wrapped = getattr(nodes[key].value, 'pialert_password_wrapped', False)
        replacements.append((start, end, config_value_literal(key, mask_secret(value), True, wrapped)))
    return _replace_byte_spans(source, replacements)


def _remove_deprecated_assignments(source):
    if not DEPRECATED_KEYS:
        return source
    pattern = re.compile(
        r'^[ \t]*#?[ \t]*(?:' + '|'.join(re.escape(key) for key in DEPRECATED_KEYS) +
        r')[ \t]*=.*(?:\r?\n|$)', re.MULTILINE)
    return pattern.sub('', source)


_SATELLITE_AUTH_KEYS = (
    'SATELLITE_HTTP_BASIC_AUTH_ACTIVE',
    'SATELLITE_HTTP_BASIC_AUTH_PASSWORD',
    'SATELLITE_HTTP_BASIC_AUTH_USER',
)


def _place_settings(source, nodes, anchor_key, keys, *, before=False, width=0):
    """Keep the original assignments, including literal passwords and comments."""
    anchor = nodes.get(anchor_key)
    if anchor is None:
        return source  # The validator reports the missing required setting.
    lines = config_source_lines(source)
    newline = '\r\n' if lines[anchor.end_lineno - 1].endswith('\r\n') else '\n'
    position = anchor.lineno - 1 if before else anchor.end_lineno
    block = []
    for key in keys:
        node = nodes.get(key)
        if node is None:
            block.append('{} = {!r}'.format(key.ljust(width), OPTIONAL_DEFAULTS[key]))
            continue
        _standalone_statement_line_span(source, node)
        start, end = node.lineno - 1, node.end_lineno
        assignment = ''.join(lines[start:end]).rstrip('\r\n')
        if width and assignment == '{} = {!r}'.format(key, OPTIONAL_DEFAULTS[key]):
            assignment = key.ljust(width) + assignment[len(key):]
        block.append(assignment)
        lines[start:end] = [''] * (end - start)

    # Keep line indexes stable even when keys originally precede the anchor.
    if not before and not lines[position - 1].endswith('\n'):
        lines[position - 1] += newline
    lines.insert(position, newline.join(block) + newline)
    result = ''.join(lines)
    return result if source.endswith('\n') else result.rstrip('\r\n')


def place_smtp_ca_file(source):
    """Keep SMTP trust settings in the mail section on editor saves and upgrades."""
    nodes = _assignment_nodes(source)
    ssl, skip = nodes.get('SMTP_SSL'), nodes.get('SMTP_SKIP_TLS')
    if ssl and (not skip or ssl.lineno < skip.lineno):
        source = _place_settings(source, nodes, 'SMTP_SSL', ('SMTP_CA_FILE',), width=26)
    else:
        # Older configurations may lack SMTP_SSL or have it appended at the end.
        source = _place_settings(source, nodes, 'SMTP_SKIP_TLS',
                                 ('SMTP_SSL', 'SMTP_CA_FILE'), before=True, width=26)
    # Remove only empty, generated sections left at the end of older files.
    return re.sub(
        r'(?m)^\r?\n# Settings added by the Pi\.Alert (?:configuration editor|'
        r'update\r?\n# Existing settings and their order were left unchanged\.)'
        r'(?:\r?\n)*\Z', '', source)


def prepare_editor_candidate(submitted_source, backup_source,
                             expected_pialert_path,
                             submitted_path='<editor>', backup_path='<backup>'):
    backup_values, _ = _editor_values(backup_source, backup_path)
    # Allow users to repair a legacy target. Validate the submitted values below.
    validate_loaded_config(backup_values, expected_pialert_path, check_targets=False)

    submitted_source, removed_scan_assignments = normalize_editor_scan_subnets(
        submitted_source, submitted_path)
    submitted_source = convert_passwords_to_raw(submitted_source, submitted_path)
    submitted_values, submitted_nodes = _editor_values(
        submitted_source, submitted_path)
    replacements = []
    restored_values = dict(submitted_values)
    changed_secrets = []

    for key in MASKED_SECRET_KEYS:
        if key not in submitted_nodes:
            continue
        old_value = backup_values.get(key, OPTIONAL_DEFAULTS.get(key, ''))
        new_value = submitted_values.get(key)
        if isinstance(old_value, str) and new_value == mask_secret(old_value):
            restored_values[key] = old_value
        if isinstance(restored_values.get(key), str):
            start, end = _node_byte_span(
                submitted_source, submitted_nodes[key].value)
            wrapped = getattr(submitted_nodes[key].value, 'pialert_password_wrapped', False)
            replacements.append((start, end, config_value_literal(key, restored_values[key], True, wrapped)))
        if restored_values.get(key) != old_value:
            changed_secrets.append(key)

    candidate = _replace_byte_spans(submitted_source, replacements)
    candidate = _remove_deprecated_assignments(candidate)

    nodes = _assignment_nodes(candidate, submitted_path)
    candidate = _place_settings(candidate, nodes, 'SATELLITE_PROXY_URL', _SATELLITE_AUTH_KEYS)
    candidate = place_smtp_ca_file(candidate)
    missing_optional = sorted(set(OPTIONAL_DEFAULTS).difference(
        nodes, _SATELLITE_AUTH_KEYS, ('SMTP_SSL', 'SMTP_CA_FILE')))
    if missing_optional:
        if candidate and not candidate.endswith('\n'):
            candidate += '\n'
        candidate += '\n# Settings added by the Pi.Alert configuration editor\n'
        for key in missing_optional:
            separator = '=' if key in RAW_PASSWORD_KEYS else ' = '
            candidate += '{}{}{}\n'.format(key, separator, config_value_literal(key, OPTIONAL_DEFAULTS[key], True))

    if len(candidate.encode('utf-8')) > MAX_CONFIG_BYTES:
        raise ConfigValidationError('configuration file is too large')
    candidate_values = load_pialert_config_source(
        candidate, submitted_path, expected_pialert_path)

    return candidate, {
        'changed_secrets': sorted(changed_secrets),
        'password_changed': 'PIALERT_WEB_PASSWORD' in changed_secrets,
        'key_count': len(candidate_values),
        'scan_subnets_assignments_removed': removed_scan_assignments,
    }


def write_source(path, source):
    data = source.encode('utf-8')
    if len(data) > MAX_CONFIG_BYTES:
        raise ConfigValidationError('configuration file is too large')
    try:
        with open(path, 'wb') as handle:
            written = handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
    except OSError as exc:
        raise ConfigValidationError('configuration output is not writable') from exc
    if written != len(data):
        raise ConfigValidationError('configuration output is incomplete')


def main():
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest='action', required=True)

    mask_parser = subparsers.add_parser('mask')
    mask_parser.add_argument('--input', required=True)
    mask_parser.add_argument('--output', required=True)

    prepare_parser = subparsers.add_parser('prepare')
    prepare_parser.add_argument('--input', required=True)
    prepare_parser.add_argument('--backup', required=True)
    prepare_parser.add_argument('--output', required=True)
    prepare_parser.add_argument('--expected-pialert-path', required=True)

    args = parser.parse_args()
    try:
        if args.action == 'mask':
            source = read_source(args.input)
            write_source(args.output, mask_config_source(source, args.input))
            return 0

        submitted = read_source(args.input)
        backup = read_source(args.backup)
        candidate, metadata = prepare_editor_candidate(
            submitted, backup, args.expected_pialert_path,
            args.input, args.backup)
        write_source(args.output, candidate)
        print(json.dumps(metadata, sort_keys=True, separators=(',', ':')))
        return 0
    except (ConfigValidationError, OSError, ValueError) as exc:
        print('Configuration editor error: {}'.format(exc), file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
