import { useForm } from "../hooks/useForm";
import FormField from "./FormField";
import ErrorMessage from "./ErrorMessage";

const ASSET_FIELDS = [
  {
    name: "name",
    label: "Asset name",
    required: true,
    maxLength: 120,
    placeholder: "Ford Maverick",
  },
  {
    name: "category",
    label: "Category",
    required: true,
    maxLength: 80,
    placeholder: "Vehicle, Tool, Appliance...",
  },
  {
    name: "make",
    label: "Make / Manufacturer",
    maxLength: 80,
  },
  {
    name: "model",
    label: "Model",
    maxLength: 80,
  },
  {
    name: "year",
    label: "Year",
    type: "number",
    min: 1,
    max: new Date().getFullYear() + 1,
    step: 1,
  },
  {
    name: "purchase_date",
    label: "Purchase date",
    type: "date",
  },
  {
    name: "purchase_price",
    label: "Purchase price ($)",
    type: "number",
    min: 0,
    max: 99999999.99,
    step: "0.01",
  },
  {
    name: "usage",
    label: "Usage",
    multiline: true,
    placeholder: "How often and where is this asset used?",
  },
  {
    name: "notes",
    label: "Notes",
    multiline: true,
    placeholder: "Additional information...",
  },
];

function getInitialValues(asset) {
  return Object.fromEntries(ASSET_FIELDS.map(({ name }) => [name, asset?.[name] ?? ""]));
}

export default function AssetForm({ asset = null, onSubmit, onCancel, saving = false, error = null }) {
  const { values, handleChange } = useForm(getInitialValues(asset));

  async function handleSubmit(event) {
    event.preventDefault();

    try {
      await onSubmit(values);
    } catch {
      // The resource hook handles errors.
    }
  }

  return (
    <form className="resource-form" onSubmit={handleSubmit}>
      <div className="form-grid">
        {ASSET_FIELDS.map((field) => (
          <FormField key={field.name} {...field} value={values[field.name]} onChange={handleChange} disabled={saving} />
        ))}
      </div>

      <ErrorMessage message={error} />

      <div className="form-actions">
        <button type="submit" disabled={saving}>
          {saving ? "Saving..." : asset ? "Save changes" : "Add asset"}
        </button>

        {onCancel && (
          <button type="button" className="button-secondary" onClick={onCancel} disabled={saving}>
            Cancel
          </button>
        )}
      </div>
    </form>
  );
}
