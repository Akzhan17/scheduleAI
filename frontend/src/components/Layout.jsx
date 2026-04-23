import { NavLink } from "react-router-dom";

const navItems = [
  { to: "/", label: "Dashboard" },
  { to: "/teachers", label: "Teachers" },
  { to: "/groups", label: "Groups" },
  { to: "/rooms", label: "Rooms" },
  { to: "/schedule", label: "Schedule" },
];

export default function Layout({ children }) {
  return (
    <div className="min-h-screen bg-[radial-gradient(circle_at_top_left,_rgba(232,185,73,0.25),_transparent_30%),linear-gradient(180deg,_#f7f4ec_0%,_#edf4ed_100%)] text-ink">
      <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
        <header className="mb-8 card overflow-hidden p-6">
          <div className="flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
            <div className="max-w-2xl">
              <p className="mb-2 text-sm font-semibold uppercase tracking-[0.3em] text-brand-700">
                AI Schedule Generator
              </p>
              <h1 className="text-4xl font-black leading-tight text-ink">
                Smart timetables for schools and colleges.
              </h1>
              <p className="mt-3 text-sm text-slate-600">
                Manage teachers, groups, and rooms in one place, then generate a
                conflict-free weekly timetable from the dashboard.
              </p>
            </div>

            <nav className="flex flex-wrap gap-3">
              {navItems.map((item) => (
                <NavLink
                  key={item.to}
                  to={item.to}
                  className={({ isActive }) =>
                    `rounded-full px-4 py-2 text-sm font-semibold transition ${
                      isActive
                        ? "bg-brand-700 text-white"
                        : "bg-white text-slate-700 hover:text-brand-700"
                    }`
                  }
                >
                  {item.label}
                </NavLink>
              ))}
            </nav>
          </div>
        </header>

        <main>{children}</main>
      </div>
    </div>
  );
}

