// All communication with the backend is in this file.
import axios from "axios";
import { useCallback, useEffect, useState } from "react";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://127.0.0.1:8000",
  timeout: 90000, // a free server can need about a minute to wake up
});

// Turn any error into { message, fields } that a page can show.
function readError(error) {
  const answer = error.response?.data;
  if (answer?.message) return { message: answer.message, fields: answer.errors || {} };
  return { message: "The server may be waking up. Please wait up to a minute and try again.", fields: {} };
}

// Load data when a page opens. "reload" is for the Try again button.
export function useApi(path) {
  const [state, setState] = useState({ data: null, error: null });

  const reload = useCallback(() => {
    setState({ data: null, error: null });
    api.get(path)
      .then((response) => setState({ data: response.data, error: null }))
      .catch((error) => setState({ data: null, error: readError(error) }));
  }, [path]);

  useEffect(reload, [reload]);
  return { ...state, reload };
}

// Send a car to the backend (used by the Price Estimator and Depreciation pages).
export function useCarRequest(path) {
  const [state, setState] = useState({ result: null, car: null, error: null, loading: false });

  async function send(car) {
    setState({ result: null, car, error: null, loading: true });
    try {
      const response = await api.post(path, car);
      setState({ result: response.data, car, error: null, loading: false });
    } catch (error) {
      setState({ result: null, car, error: readError(error), loading: false });
    }
  }

  return { ...state, send };
}
