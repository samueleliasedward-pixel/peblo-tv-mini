import React, { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { admin } from '../services/api';

const Shows: React.FC = () => {
  const [currentPage, setCurrentPage] = useState(1);
  const [searchTerm, setSearchTerm] = useState('');
  const [filterSection, setFilterSection] = useState('');
  const [filterStatus, setFilterStatus] = useState('');
  const itemsPerPage = 5;

  const { data, isLoading, error } = useQuery({
    queryKey: ['shows'],
    queryFn: () => admin.getShows().then(res => res.data),
  });

  const handleLogout = () => {
    localStorage.removeItem('token');
    window.location.href = '/login';
  };

  // Filter shows
  const filteredShows = data?.filter((show: any) => {
    const matchesSearch = show.title.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesSection = filterSection ? show.section === filterSection : true;
    const matchesStatus = filterStatus ? show.status === filterStatus : true;
    return matchesSearch && matchesSection && matchesStatus;
  }) || [];

  // Paginate
  const totalPages = Math.ceil(filteredShows.length / itemsPerPage);
  const paginatedShows = filteredShows.slice(
    (currentPage - 1) * itemsPerPage,
    currentPage * itemsPerPage
  );

  const goToPage = (page: number) => {
    setCurrentPage(Math.max(1, Math.min(page, totalPages)));
  };

  if (isLoading) return <div className="loading">Loading shows...</div>;
  if (error) return <div className="error">Error loading shows</div>;

  return (
    <div className="cms-container">
      <header className="cms-header">
        <h1>Peblo CMS</h1>
        <nav>
          <Link to="/shows">Shows</Link>
          <Link to="/publish">Publish</Link>
          <button onClick={handleLogout}>Logout</button>
        </nav>
      </header>

      <div className="content">
        <div className="toolbar">
          <h2>Shows</h2>
          <Link to="/shows/new" className="btn-primary">
            + New Show
          </Link>
        </div>

        {/* Filters */}
        <div className="filters">
          <input
            type="text"
            placeholder="Search shows..."
            value={searchTerm}
            onChange={(e) => {
              setSearchTerm(e.target.value);
              setCurrentPage(1);
            }}
            className="filter-input"
          />
          <select
            value={filterSection}
            onChange={(e) => {
              setFilterSection(e.target.value);
              setCurrentPage(1);
            }}
            className="filter-select"
          >
            <option value="">All Sections</option>
            <option value="featured">Featured</option>
            <option value="series">Series</option>
            <option value="minisodes">Minisodes</option>
            <option value="songs">Songs</option>
          </select>
          <select
            value={filterStatus}
            onChange={(e) => {
              setFilterStatus(e.target.value);
              setCurrentPage(1);
            }}
            className="filter-select"
          >
            <option value="">All Status</option>
            <option value="draft">Draft</option>
            <option value="published">Published</option>
            <option value="archived">Archived</option>
          </select>
          <span className="result-count">{filteredShows.length} shows</span>
        </div>

        <div className="shows-grid">
          {paginatedShows.map((show: any) => (
            <div key={show.id} className="show-card">
              <div className="show-info">
                <h3>{show.title}</h3>
                <p className="show-status">Status: <span className={`status-${show.status}`}>{show.status}</span></p>
                <p className="show-section">Section: {show.section || 'Not set'}</p>
                <Link to={`/shows/${show.id}`} className="btn-secondary">
                  Edit
                </Link>
              </div>
            </div>
          ))}
        </div>

        {/* Pagination */}
        {totalPages > 1 && (
          <div className="pagination">
            <button
              onClick={() => goToPage(currentPage - 1)}
              disabled={currentPage === 1}
              className="pagination-btn"
            >
              ← Previous
            </button>
            <span className="pagination-info">
              Page {currentPage} of {totalPages}
            </span>
            <button
              onClick={() => goToPage(currentPage + 1)}
              disabled={currentPage === totalPages}
              className="pagination-btn"
            >
              Next →
            </button>
          </div>
        )}
      </div>
    </div>
  );
};

export default Shows;