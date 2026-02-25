import { Outlet } from 'react-router-dom'
import Navbar from './Navbar'

export default function Layout() {
  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />
      <main className="flex-1 max-w-7xl mx-auto w-full px-4 sm:px-6 lg:px-8 py-8">
        <Outlet />
      </main>
      <footer className="border-t border-slate-800 py-4 text-center text-slate-600 text-xs">
        AI Job Email Generator &mdash; Powered by LangGraph + OpenAI / Anthropic
      </footer>
    </div>
  )
}
