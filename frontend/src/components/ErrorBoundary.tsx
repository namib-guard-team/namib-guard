import { Component, type ReactNode } from 'react'

export default class ErrorBoundary extends Component<{ children: ReactNode; onFailure?: () => void }, { failed: boolean }> {
  state = { failed: false }

  static getDerivedStateFromError() {
    return { failed: true }
  }

  componentDidCatch() {
    this.props.onFailure?.()
  }

  render() {
    if (!this.state.failed) return this.props.children
    return <section role="alert" className="cockpit-panel">
      <h2>Cette vue n’a pas pu être chargée.</h2>
      <p>Les données restent indisponibles. Danger non écarté.</p>
      <button className="neutral-button" onClick={() => this.setState({ failed: false })}>Réessayer l’affichage</button>
    </section>
  }
}
