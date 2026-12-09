import { useId } from "react";

export default function FormField({ label, multiline = false, ...props }) {
  const id = useId();

  return (
    <div className="form-field">
      <label htmlFor={id}>
        {label}
        {props.required && " *"}
      </label>

      {multiline ? <textarea id={id} rows={4} {...props} /> : <input id={id} {...props} />}
    </div>
  );
}
