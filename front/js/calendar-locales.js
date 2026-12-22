// FullCalendar 6.1 does not ship Irish or Maltese translations.
(function (locales) {
  'use strict';
  const additional = [
    {
      code: 'ga',
      week: {dow: 1, doy: 4},
      buttonText: {
        prev: 'Siar', next: 'Ar aghaidh', today: 'Inniu', year: 'Bliain',
        month: 'Mí', week: 'Seachtain', day: 'Lá', list: 'Liosta'
      },
      buttonHints: {prev: 'Siar', next: 'Ar aghaidh', today: 'Inniu'},
      weekText: 'S', weekTextLong: 'Seachtain', allDayText: 'An lá ar fad',
      moreLinkText: 'Tuilleadh', noEventsText: 'Níl aon imeachtaí le taispeáint'
    },
    {
      code: 'mt',
      week: {dow: 1, doy: 4},
      buttonText: {
        prev: 'Ta’ qabel', next: 'Li jmiss', today: 'Illum', year: 'Sena',
        month: 'Xahar', week: 'Ġimgħa', day: 'Jum', list: 'Lista'
      },
      buttonHints: {prev: 'Ta’ qabel', next: 'Li jmiss', today: 'Illum'},
      weekText: 'Ġ', weekTextLong: 'Ġimgħa', allDayText: 'Il-ġurnata kollha',
      moreLinkText: 'Aktar', noEventsText: 'Ma hemm l-ebda avveniment x’turi'
    }
  ];
  // Some browser builds omit both locales from Intl.DateTimeFormat.
  const months = {
    ga: ['Eanáir', 'Feabhra', 'Márta', 'Aibreán', 'Bealtaine', 'Meitheamh', 'Iúil', 'Lúnasa', 'Meán Fómhair', 'Deireadh Fómhair', 'Samhain', 'Nollaig'],
    mt: ['Jannar', 'Frar', 'Marzu', 'April', 'Mejju', 'Ġunju', 'Lulju', 'Awwissu', 'Settembru', 'Ottubru', 'Novembru', 'Diċembru']
  };
  const weekdays = {
    ga: ['Domh', 'Luan', 'Máirt', 'Céad', 'Déar', 'Aoine', 'Sath'],
    mt: ['Ħad', 'Tne', 'Tli', 'Erb', 'Ħam', 'Ġim', 'Sib']
  };
  additional.forEach(function (locale) {
    const code = locale.code;
    if (!Intl.DateTimeFormat.supportedLocalesOf(code).length) {
      const dateText = d => d.day + ' ' + months[code][d.month] + ' ' + d.year;
      locale.titleFormat = function ({start, end}) {
        if (!end || dateText(start) === dateText(end)) return dateText(start);
        if (start.day === 1 && start.month === end.month && end.day === new Date(Date.UTC(end.year, end.month + 1, 0)).getUTCDate()) {
          return months[code][start.month] + ' ' + start.year;
        }
        return dateText(start) + ' – ' + dateText(end);
      };
      locale.dayHeaderFormat = ({date}) => weekdays[code][date.marker.getUTCDay()] + ' ' + date.day;
      locale.slotLabelContent = function ({view, date, text, level}) {
        const day = weekdays[code][date.getDay()] + ' ' + date.getDate();
        if (view.type === 'resourceTimelineWeek') return day;
        if (view.type === 'timeline' && level === 0 && view.currentEnd - view.currentStart > 86400000) {
          return day + '/' + (date.getMonth() + 1);
        }
        return text;
      };
    }
    if (!locales.some(existing => existing.code === locale.code)) locales.push(locale);
  });
})(window.FullCalendar.globalLocales);
