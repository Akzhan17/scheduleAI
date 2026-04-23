import { useEffect, useState } from "react";
import { api } from "../api/resources";
import PageHeader from "../components/PageHeader";

const summaryCards = [
  { key: "teachers", label: "Teachers" },
  { key: "groups", label: "Groups" },
  { key: "rooms", label: "Rooms" },
  { key: "entries", label: "Scheduled Lessons" },
];

export default function DashboardPage() {
  const [stats, setStats] = useState({
    teachers: 0,
    groups: 0,
    rooms: 0,
    entries: 0,
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const loadData = async () => {
    setLoading(true);
    setError("");
    try {
      const [teachers, groups, rooms, schedule] = await Promise.all([
        api.listTeachers(),
        api.listGroups(),
        api.listRooms(),
        api.getSchedule(),
      ]);
      setStats({
        teachers: teachers.length,
        groups: groups.length,
        rooms: rooms.length,
        entries: schedule.total_entries,
      });
    } catch (requestError) {
      setError(
        requestError?.response?.data?.detail ||
          requestError.message ||
          "Unable to load dashboard data."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const onGenerate = async () => {
    setMessage("");
    setError("");
    try {
      const response = await api.generateSchedule();
      setMessage(
        `Schedule generated successfully with ${response.total_entries} lesson slots.`
      );
      await loadData();
    } catch (requestError) {
      setError(
        requestError?.response?.data?.detail ||
          requestError.message ||
          "Schedule generation failed."
      );
    }
  };

  return (
    <div className="space-y-6">
      <section className="card p-6">
        <PageHeader
          eyebrow="Control Center"
          title="Generate and monitor the weekly timetable"
          description="Keep your data clean, then run the AI scheduler to produce a conflict-free week with teacher, room, and group constraints."
          actions={
            <button className="button-primary" onClick={onGenerate} type="button">
              Generate Schedule
            </button>
          }
        />

        {message ? (
          <p className="rounded-2xl bg-emerald-50 px-4 py-3 text-sm text-emerald-700">
            {message}
          </p>
        ) : null}
        {error ? (
          <p className="rounded-2xl bg-rose-50 px-4 py-3 text-sm text-rose-700">
            {error}
          </p>
        ) : null}
      </section>

      <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {summaryCards.map((card) => (
          <article key={card.key} className="card p-6">
            <p className="text-sm font-semibold uppercase tracking-[0.3em] text-slate-500">
              {card.label}
            </p>
            <p className="mt-4 text-4xl font-black text-ink">
              {loading ? "..." : stats[card.key]}
            </p>
          </article>
        ))}
      </section>

      <section className="grid gap-6 lg:grid-cols-2">
        <article className="card p-6">
          <h3 className="text-xl font-bold text-ink">Recommended data format</h3>
          <p className="mt-3 text-sm text-slate-600">
            Add teachers with their subject, then create groups with
            <span className="font-semibold"> required lessons</span> in JSON form,
            for example <code>{"{\"Math\": 4, \"Physics\": 3}"}</code>.
          </p>
        </article>

        <article className="card p-6">
          <h3 className="text-xl font-bold text-ink">Deployment-ready frontend</h3>
          <p className="mt-3 text-sm text-slate-600">
            Set <code>VITE_API_URL</code> for production builds or keep the default
            Railway placeholder in <code>src/api/client.js</code>.
          </p>
        </article>
      </section>
    </div>
  );
}

