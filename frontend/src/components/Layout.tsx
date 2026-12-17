import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import { LogOut, Upload, Home } from 'lucide-react'

export default function Layout({ children }: { children: React.ReactNode }) {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  return (
    <div className="min-h-screen bg-gray-900">
      <nav className="bg-gray-800 border-b border-gray-700">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16">
            <div className="flex">
              <Link to="/" className="flex items-center px-3 py-2 text-white hover:bg-gray-700 rounded-md">
                <Home className="w-5 h-5 mr-2" />
                Dashboard
              </Link>
              <Link to="/upload" className="flex items-center px-3 py-2 text-white hover:bg-gray-700 rounded-md ml-2">
                <Upload className="w-5 h-5 mr-2" />
                Upload Document
              </Link>
            </div>
            <div className="flex items-center">
              <span className="text-gray-300 mr-4">{user?.full_name}</span>
              <button
                onClick={handleLogout}
                className="flex items-center px-3 py-2 text-white hover:bg-gray-700 rounded-md"
              >
                <LogOut className="w-5 h-5 mr-2" />
                Logout
              </button>
            </div>
          </div>
        </div>
      </nav>
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {children}
      </main>
    </div>
  )
}
