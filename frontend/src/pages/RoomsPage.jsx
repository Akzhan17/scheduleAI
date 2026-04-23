import CrudPage from "../components/CrudPage";
import { api } from "../api/resources";

export default function RoomsPage() {
  return (
    <CrudPage
      eyebrow="Facilities"
      title="Rooms CRUD"
      description="Rooms are selected by capacity so every generated lesson has a valid classroom."
      initialValues={{ name: "", capacity: 30 }}
      fields={[
        { name: "name", label: "Room Name", type: "text", placeholder: "A-101" },
        { name: "capacity", label: "Capacity", type: "number", placeholder: "30" },
      ]}
      listItems={api.listRooms}
      saveItem={(id, payload) =>
        id ? api.updateRoom(id, payload) : api.createRoom(payload)
      }
      deleteItem={api.deleteRoom}
      renderItem={(item) => (
        <>
          <h3 className="text-lg font-bold text-ink">{item.name}</h3>
          <p className="mt-2 text-sm text-slate-600">Capacity: {item.capacity}</p>
        </>
      )}
    />
  );
}

