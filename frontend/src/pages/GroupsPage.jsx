import CrudPage from "../components/CrudPage";
import { api } from "../api/resources";

const initialJson = '{\n  "Mathematics": 4,\n  "Physics": 3\n}';

export default function GroupsPage() {
  return (
    <CrudPage
      eyebrow="Students"
      title="Groups CRUD"
      description="Each group stores size, lesson limits, and required weekly lessons by subject."
      initialValues={{
        name: "",
        size: 25,
        max_lessons_per_day: 5,
        required_lessons: initialJson,
      }}
      fields={[
        { name: "name", label: "Group Name", type: "text", placeholder: "CS-101" },
        { name: "size", label: "Group Size", type: "number", placeholder: "25" },
        {
          name: "max_lessons_per_day",
          label: "Max Lessons Per Day",
          type: "number",
          placeholder: "5",
        },
        {
          name: "required_lessons",
          label: "Required Lessons JSON",
          type: "textarea",
          placeholder: initialJson,
        },
      ]}
      listItems={async () => {
        const groups = await api.listGroups();
        return groups.map((group) => ({
          ...group,
          required_lessons: JSON.stringify(group.required_lessons, null, 2),
        }));
      }}
      saveItem={(id, payload) =>
        id ? api.updateGroup(id, payload) : api.createGroup(payload)
      }
      deleteItem={api.deleteGroup}
      transformBeforeSave={(form) => ({
        name: form.name,
        size: Number(form.size),
        max_lessons_per_day: Number(form.max_lessons_per_day),
        required_lessons: JSON.parse(form.required_lessons),
      })}
      renderItem={(item) => (
        <>
          <h3 className="text-lg font-bold text-ink">{item.name}</h3>
          <p className="mt-2 text-sm text-slate-600">Size: {item.size}</p>
          <p className="text-sm text-slate-600">
            Max lessons/day: {item.max_lessons_per_day}
          </p>
          <pre className="mt-4 overflow-x-auto rounded-2xl bg-white p-4 text-xs text-slate-700">
            {item.required_lessons}
          </pre>
        </>
      )}
    />
  );
}

