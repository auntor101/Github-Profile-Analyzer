import { Link } from 'react-router-dom';
import { Github } from 'lucide-react';

export default function Header() {
  return (
    <header className="bg-white shadow-sm border-b border-gray-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center py-4">
          <Link to="/" className="flex items-center space-x-2 hover:opacity-80 transition">
            <Github className="w-8 h-8 text-primary-600" />
            <span className="text-xl font-bold text-gray-900">
              GitHub Portfolio Analyzer
            </span>
          </Link>
          
          <nav className="hidden md:flex items-center space-x-6">
            <Link
              to="/"
              className="text-gray-700 hover:text-primary-600 transition font-medium"
            >
              Home
            </Link>
            <a
              href="/api/docs"
              target="_blank"
              rel="noopener noreferrer"
              className="text-gray-700 hover:text-primary-600 transition font-medium"
            >
              API Docs
            </a>
            <a
              href="https://github.com"
              target="_blank"
              rel="noopener noreferrer"
              className="bg-primary-600 text-white px-4 py-2 rounded-lg hover:bg-primary-700 transition font-medium"
            >
              View on GitHub
            </a>
          </nav>
        </div>
      </div>
    </header>
  );
}

