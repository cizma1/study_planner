// An input with its label and error. Extra props go to the input.
export default function FormField({ id, label, error, describedBy, ...inputProps }) {
  const errorId = `${id}-error`
  const description = [describedBy, error && errorId].filter(Boolean).join(' ')

  return (
    <div className="field">
      <label htmlFor={id}>{label}</label>
      <input
        id={id}
        name={id}
        aria-invalid={Boolean(error)}
        aria-describedby={description || undefined}
        {...inputProps}
      />
      {error && (
        <p id={errorId} className="error" role="alert">
          {error}
        </p>
      )}
    </div>
  )
}
