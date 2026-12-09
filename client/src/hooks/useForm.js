import { useState } from "react";

export function useForm(initialValues) {
  const [values, setValues] = useState(initialValues);

  function handleChange(event) {
    const { name, value, type, checked } = event.target;

    setValues((previous) => ({
      ...previous,
      [name]: type === "checkbox" ? checked : value,
    }));
  }

  function reset(nextValues = initialValues) {
    setValues(nextValues);
  }

  return {
    values,
    handleChange,
    reset,
  };
}
