import CrudPage from "../components/CrudPage";
import { api } from "../api/resources";

export default function TeachersPage() {
  return (
    <CrudPage
      eyebrow="Staff"
      title="Teachers CRUD"
      description="Each teacher is tied to one subject and a per-day lesson limit used by the scheduler."
      initialValues={{ name: "", subject: "", max_lessons_per_day: 4 }}
      fields={[
        { name: "name", label: "Full Name", type: "text", placeholder: "Jane Carter" },
        { name: "subject", label: "Subject", type: "text", placeholder: "Mathematics" },
        {
          name: "max_lessons_per_day",
          label: "Max Lessons Per Day",
          type: "number",
          placeholder: "4",
        },
      ]}
      listItems={api.listTeachers}
      saveItem={(id, payload) =>
        id ? api.updateTeacher(id, payload) : api.createTeacher(payload)
      }
      deleteItem={api.deleteTeacher}
      renderItem={(item) => (
        <>
          <h3 className="text-lg font-bold text-ink">{item.name}</h3>
          <p className="mt-2 text-sm text-slate-600">Subject: {item.subject}</p>
          <p className="text-sm text-slate-600">
            Max lessons/day: {item.max_lessons_per_day}
          </p>
        </>
      )}
    />
  );
}

