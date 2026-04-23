const dayLabels = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"];
const subjectColors = [
  "bg-sky-100 text-sky-800",
  "bg-emerald-100 text-emerald-800",
  "bg-amber-100 text-amber-800",
  "bg-fuchsia-100 text-fuchsia-800",
  "bg-rose-100 text-rose-800",
  "bg-indigo-100 text-indigo-800",
];

const colorForSubject = (subject) => {
  let hash = 0;
  for (let index = 0; index < subject.length; index += 1) {
    hash += subject.charCodeAt(index);
  }
  return subjectColors[hash % subjectColors.length];
};

export default function ScheduleGrid({ schedule }) {
  const maxSlot =
    schedule.days.reduce((highest, day) => {
      const dayHighest = day.lessons.reduce(
        (current, lesson) => Math.max(current, lesson.slot_index),
        0
      );
      return Math.max(highest, dayHighest);
    }, 0) + 1;

  const matrix = dayLabels.map((label, dayIndex) => {
    const day = schedule.days.find((item) => item.day_index === dayIndex);
    const row = Array.from({ length: maxSlot }, () => null);
    day?.lessons.forEach((lesson) => {
      row[lesson.slot_index] = lesson;
    });
    return { label, row };
  });

  return (
    <div className="overflow-x-auto">
      <table className="min-w-full border-separate border-spacing-3">
        <thead>
          <tr>
            <th className="px-4 py-2 text-left text-xs uppercase tracking-[0.3em] text-slate-500">
              Day
            </th>
            {Array.from({ length: maxSlot }, (_, index) => (
              <th
                key={index}
                className="px-4 py-2 text-left text-xs uppercase tracking-[0.3em] text-slate-500"
              >
                Slot {index + 1}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {matrix.map(({ label, row }) => (
            <tr key={label}>
              <td className="rounded-2xl bg-brand-50 px-4 py-4 font-bold text-brand-700">
                {label}
              </td>
              {row.map((lesson, index) => (
                <td key={`${label}-${index}`} className="align-top">
                  {lesson ? (
                    <div
                      className={`min-h-28 rounded-3xl border border-white/80 p-4 ${colorForSubject(
                        lesson.subject
                      )}`}
                    >
                      <p className="font-bold">{lesson.subject}</p>
                      <p className="mt-2 text-sm">{lesson.teacher_name}</p>
                      <p className="text-sm opacity-80">{lesson.room_name}</p>
                    </div>
                  ) : (
                    <div className="min-h-28 rounded-3xl border border-dashed border-slate-200 bg-white/70" />
                  )}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

