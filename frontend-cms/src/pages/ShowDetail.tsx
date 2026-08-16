import React, { useState, useEffect } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { admin } from '../services/api';

const ShowDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [episodes, setEpisodes] = useState<any[]>([]);
  const [artwork, setArtwork] = useState<any>({});

  // Get show details
  const { data: show, isLoading } = useQuery({
    queryKey: ['show', id],
    queryFn: () => admin.getShows().then(res => res.data.find((s: any) => s.id === parseInt(id!))),
    enabled: !!id,
  });

  const handleLogout = () => {
    localStorage.removeItem('token');
    window.location.href = '/login';
  };

  if (isLoading) return <div className="loading">Loading show...</div>;
  if (!show) return <div className="error">Show not found</div>;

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
          <Link to="/shows" className="btn-secondary">← Back to Shows</Link>
          <h2>{show.title}</h2>
        </div>

        <div className="show-detail">
          <div className="show-info">
            <p><strong>Synopsis:</strong> {show.synopsis || 'No synopsis'}</p>
            <p><strong>Section:</strong> {show.section || 'Not set'}</p>
            <p><strong>Status:</strong> {show.status}</p>
          </div>

          <div className="episodes-section">
            <h3>Episodes</h3>
            <p>Episode management coming soon...</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ShowDetail;