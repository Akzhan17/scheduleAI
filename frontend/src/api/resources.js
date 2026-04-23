import client from "./client";

export const api = {
  listTeachers: async () => (await client.get("/teachers")).data,
  createTeacher: async (payload) => (await client.post("/teachers", payload)).data,
  updateTeacher: async (id, payload) =>
    (await client.put(`/teachers/${id}`, payload)).data,
  deleteTeacher: async (id) => client.delete(`/teachers/${id}`),

  listGroups: async () => (await client.get("/groups")).data,
  createGroup: async (payload) => (await client.post("/groups", payload)).data,
  updateGroup: async (id, payload) =>
    (await client.put(`/groups/${id}`, payload)).data,
  deleteGroup: async (id) => client.delete(`/groups/${id}`),

  listRooms: async () => (await client.get("/rooms")).data,
  createRoom: async (payload) => (await client.post("/rooms", payload)).data,
  updateRoom: async (id, payload) =>
    (await client.put(`/rooms/${id}`, payload)).data,
  deleteRoom: async (id) => client.delete(`/rooms/${id}`),

  generateSchedule: async () => (await client.post("/schedule/generate")).data,
  getSchedule: async () => (await client.get("/schedule")).data,
  getScheduleByGroup: async (groupId) =>
    (await client.get(`/schedule/${groupId}`)).data,
};

