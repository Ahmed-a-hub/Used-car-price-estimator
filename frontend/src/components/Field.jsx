// One form field: label, input or dropdown, and its error message.
export default function Field({ name, label, value, onChange, error, required, options, hint, ...rest }) {
  const shared = {
    id: name,
    name,
    value,
    onChange: (event) => onChange(name, event.target.value),
    "aria-required": required,
    "aria-invalid": Boolean(error),
    "aria-describedby": error ? `${name}-error` : hint ? `${name}-hint` : undefined,
    ...rest,
  };

  return (
    <div className="field">
      <label htmlFor={name}>
        {label} {required ? <span className="required" aria-hidden="true">*</span> : <span className="muted">(optional)</span>}
      </label>
      {options ? (
        <select {...shared}>
          <option value="">{required ? "Choose…" : "Not sure"}</option>
          {options.map((option) => <option key={option}>{option}</option>)}
        </select>
      ) : (
        <input type="text" inputMode="numeric" autoComplete="off" {...shared} />
      )}
      {error ? <p className="field-error" id={`${name}-error`}>{error}</p>
        : hint && <p className="muted field-hint" id={`${name}-hint`}>{hint}</p>}
    </div>
  );
}
