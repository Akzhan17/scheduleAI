import { useEffect, useState } from "react";
import PageHeader from "./PageHeader";

const formatError = (error) =>
  error?.response?.data?.detail || error.message || "Request failed.";

export default function CrudPage({
  eyebrow,
  title,
  description,
  initialValues,
  fields,
  listItems,
  saveItem,
  deleteItem,
  transformBeforeSave = (value) => value,
  renderItem,
}) {
  const [items, setItems] = useState([]);
  const [form, setForm] = useState(initialValues);
  const [editingId, setEditingId] = useState(null);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const loadItems = async () => {
    setLoading(true);
    setError("");
    try {
      const response = await listItems();
      setItems(response);
    } catch (requestError) {
      setError(formatError(requestError));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadItems();
  }, []);

  const resetForm = () => {
    setForm(initialValues);
    setEditingId(null);
  };

  const onSubmit = async (event) => {
    event.preventDefault();
    setSubmitting(true);
    setError("");
    setMessage("");

    try {
      await saveItem(editingId, transformBeforeSave(form));
      setMessage(editingId ? "Item updated successfully." : "Item created successfully.");
      resetForm();
      await loadItems();
    } catch (requestError) {
      setError(formatError(requestError));
    } finally {
      setSubmitting(false);
    }
  };

  const onDelete = async (id) => {
    setError("");
    setMessage("");
    try {
      await deleteItem(id);
      if (editingId === id) {
        resetForm();
      }
      setMessage("Item removed successfully.");
      await loadItems();
    } catch (requestError) {
      setError(formatError(requestError));
    }
  };

  const onEdit = (item) => {
    setEditingId(item.id);
    setForm(item);
    setMessage("");
    setError("");
  };

  return (
    <div className="grid gap-6 lg:grid-cols-[420px,1fr]">
      <section className="card p-6">
        <PageHeader
          eyebrow={eyebrow}
          title={title}
          description={description}
        />

        <form className="space-y-4" onSubmit={onSubmit}>
          {fields.map((field) => (
            <label key={field.name} className="block">
              <span className="mb-2 block text-sm font-semibold text-slate-700">
                {field.label}
              </span>
              {field.type === "textarea" ? (
                <textarea
                  className="input min-h-32"
                  value={form[field.name] ?? ""}
                  onChange={(event) =>
                    setForm((current) => ({
                      ...current,
                      [field.name]: event.target.value,
                    }))
                  }
                  placeholder={field.placeholder}
                />
              ) : (
                <input
                  className="input"
                  type={field.type}
                  value={form[field.name] ?? ""}
                  onChange={(event) =>
                    setForm((current) => ({
                      ...current,
                      [field.name]:
                        field.type === "number"
                          ? Number(event.target.value)
                          : event.target.value,
                    }))
                  }
                  placeholder={field.placeholder}
                />
              )}
            </label>
          ))}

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

          <div className="flex flex-wrap gap-3">
            <button className="button-primary" disabled={submitting} type="submit">
              {editingId ? "Update" : "Create"}
            </button>
            <button
              className="button-secondary"
              type="button"
              onClick={resetForm}
            >
              Clear
            </button>
          </div>
        </form>
      </section>

      <section className="card p-6">
        <div className="mb-4 flex items-center justify-between">
          <h3 className="text-xl font-bold text-ink">Current Records</h3>
          <button className="button-secondary" onClick={loadItems} type="button">
            Refresh
          </button>
        </div>

        {loading ? (
          <p className="text-sm text-slate-500">Loading data...</p>
        ) : items.length === 0 ? (
          <p className="rounded-2xl bg-slate-50 px-4 py-4 text-sm text-slate-600">
            No records yet.
          </p>
        ) : (
          <div className="grid gap-4">
            {items.map((item) => (
              <article
                key={item.id}
                className="rounded-3xl border border-slate-200 bg-slate-50 p-5"
              >
                {renderItem(item)}
                <div className="mt-4 flex gap-3">
                  <button
                    className="button-secondary"
                    type="button"
                    onClick={() => onEdit(item)}
                  >
                    Edit
                  </button>
                  <button
                    className="button-danger"
                    type="button"
                    onClick={() => onDelete(item.id)}
                  >
                    Delete
                  </button>
                </div>
              </article>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}

