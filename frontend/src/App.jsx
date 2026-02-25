import { Routes, Route, Navigate } from 'react-router-dom'
import Layout from './components/Layout'
import Home from './pages/Home'
import EmailGenerator from './pages/EmailGenerator'
import Users from './pages/Users'
import Items from './pages/Items'

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Layout />}>
        <Route index element={<Home />} />
        <Route path="generate" element={<EmailGenerator />} />
        <Route path="users" element={<Users />} />
        <Route path="items" element={<Items />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  )
}
