import { useForm } from "../hooks/useForm";
import FormField from "./FormField";
import ErrorMessage from "./ErrorMessage";

const MAINTENANCE_FIELDS = [
  {
    name: "title",
    label: "Task name",
    required: true,
    maxLength: 120,
    placeholder: "Oil change",
  },
  {
    name: "interval",
    label: "Maintenance interval",
    maxLength: 120,
    placeholder: "Every 5,000 miles",
  },
  {
    name: "due_date",
    label: "Due date",
    type: "date",
  },
  {
    name: "cost",
    label: "Cost ($)",
    type: "number",
    min: 0,
    max: 99999999.99,
    step: 0.01,
  },
  {
    name: "description",
    label: "Description",
    multiline: true,
    placeholder: "Replace engine oil and filter...",
  },
];

function getInitialValues(record) {
  return Object.fromEntries(MAINTENANCE_FIELDS.map(({ name }) => [name, record?.[name] ?? ""]));
}

export default function MaintenanceForm({ record = null, onSubmit, onCancel, saving = false, error = null }) {
  const { values, handleChange } = useForm(getInitialValues(record));

  async function handleSubmit(event) {
    event.preventDefault();

    try {
      await onSubmit(values);
    } catch {
      // Errors are displayed through the error prop.
    }
  }

  return (
    <form className="resource-form" onSubmit={handleSubmit}>
      <div className="form-grid">
        {MAINTENANCE_FIELDS.map((field) => (
          <FormField key={field.name} {...field} value={values[field.name]} onChange={handleChange} disabled={saving} />
        ))}
      </div>

      <ErrorMessage message={error} />

      <div className="form-actions">
        <button type="submit" disabled={saving}>
          {saving ? "Saving..." : record ? "Save changes" : "Add maintenance"}
        </button>

        <button type="button" className="button-secondary" onClick={onCancel} disabled={saving}>
          Cancel
        </button>
      </div>
    </form>
  );
}
