import { Component } from "react";

// If a page crashes, show a message instead of a blank page. React allows this only in a class component.
export default class ErrorBoundary extends Component {
  state = { failed: false };

  static getDerivedStateFromError() {
    return { failed: true };
  }

  render() {
    if (!this.state.failed) return this.props.children;
    return (
      <main className="container">
        <h1>Something went wrong</h1>
        <p>Please reload the page.</p>
        <button className="button" onClick={() => window.location.assign("/")}>Go to the home page</button>
      </main>
    );
  }
}
