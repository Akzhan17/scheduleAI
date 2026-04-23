import { useEffect, useMemo, useState } from "react";
import { api } from "../api/resources";
import PageHeader from "../components/PageHeader";
import ScheduleGrid from "../components/ScheduleGrid";

export default function SchedulePage() {
  const [schedule, setSchedule] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [groupFilter, setGroupFilter] = useState("");
  const [teacherFilter, setTeacherFilter] = useState("");

  const loadSchedule = async () => {
    setLoading(true);
    setError("");
    try {
      const response = await api.getSchedule();
      setSchedule(response.groups);
    } catch (requestError) {
      setError(
        requestError?.response?.data?.detail ||
          requestError.message ||
          "Unable to load schedule."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSchedule();
  }, []);

  const teacherOptions = useMemo(() => {
    const unique = new Set();
    schedule.forEach((group) => {
      group.days.forEach((day) => {
        day.lessons.forEach((lesson) => unique.add(lesson.teacher_name));
      });
    });
    return Array.from(unique).sort();
  }, [schedule]);

  const filteredGroups = useMemo(() => {
    const groupScoped = groupFilter
      ? schedule.filter((group) => String(group.group_id) === groupFilter)
      : schedule;

    if (!teacherFilter) {
      return groupScoped;
    }

    return groupScoped
      .map((group) => ({
        ...group,
        days: group.days
          .map((day) => ({
            ...day,
            lessons: day.lessons.filter(
              (lesson) => lesson.teacher_name === teacherFilter
            ),
          }))
          .filter((day) => day.lessons.length > 0),
      }))
      .filter((group) => group.days.length > 0);
  }, [groupFilter, schedule, teacherFilter]);

  return (
    <div className="space-y-6">
      <section className="card p-6">
        <PageHeader
          eyebrow="Timetable"
          title="Weekly schedule grid"
          description="Filter the generated timetable by group or teacher and inspect each week as a color-coded grid."
          actions={
            <button className="button-secondary" onClick={loadSchedule} type="button">
              Refresh
            </button>
          }
        />

        <div className="grid gap-4 md:grid-cols-2">
          <label className="block">
            <span className="mb-2 block text-sm font-semibold text-slate-700">
              Filter by group
            </span>
            <select
              className="input"
              value={groupFilter}
              onChange={(event) => setGroupFilter(event.target.value)}
            >
              <option value="">All groups</option>
              {schedule.map((group) => (
                <option key={group.group_id} value={group.group_id}>
                  {group.group_name}
                </option>
              ))}
            </select>
          </label>

          <label className="block">
            <span className="mb-2 block text-sm font-semibold text-slate-700">
              Filter by teacher
            </span>
            <select
              className="input"
              value={teacherFilter}
              onChange={(event) => setTeacherFilter(event.target.value)}
            >
              <option value="">All teachers</option>
              {teacherOptions.map((teacher) => (
                <option key={teacher} value={teacher}>
                  {teacher}
                </option>
              ))}
            </select>
          </label>
        </div>
      </section>

      {error ? (
        <p className="rounded-2xl bg-rose-50 px-4 py-3 text-sm text-rose-700">
          {error}
        </p>
      ) : null}

      {loading ? (
        <section className="card p-6">
          <p className="text-sm text-slate-500">Loading schedule...</p>
        </section>
      ) : filteredGroups.length === 0 ? (
        <section className="card p-6">
          <p className="text-sm text-slate-600">
            No schedule yet. Add data and generate a timetable from the dashboard.
          </p>
        </section>
      ) : (
        filteredGroups.map((group) => (
          <section key={group.group_id} className="card p-6">
            <div className="mb-5">
              <p className="text-xs font-semibold uppercase tracking-[0.3em] text-brand-700">
                Group
              </p>
              <h3 className="mt-2 text-2xl font-black text-ink">
                {group.group_name}
              </h3>
            </div>
            <ScheduleGrid schedule={group} />
          </section>
        ))
      )}
    </div>
  );
}
