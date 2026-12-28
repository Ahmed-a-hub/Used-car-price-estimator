import { useEffect, useState } from "react";

// After 5 seconds we explain why it is slow: a free server sleeps when nobody uses it.
export default function Loader({ text = "Loading" }) {
  const [slow, setSlow] = useState(false);
  useEffect(() => {
    const timer = setTimeout(() => setSlow(true), 5000);
    return () => clearTimeout(timer);
  }, []);

  return (
    <div className="loader" role="status">
      <span className="spinner" aria-hidden="true" />
      <span>{text}… {slow && "The server may be waking up. This can take up to a minute."}</span>
    </div>
  );
}
