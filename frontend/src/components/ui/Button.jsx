export default function Button({ variant = "primary", type = "button", children, ...props }) {
  return (
    <button type={type} className={`btn btn--${variant} btn--form-action`} {...props}>
      {children}
    </button>
  );
}
