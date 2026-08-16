import React from 'react';
import { useSearchParams, Link } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { catalog } from '../services/api';

const Search: React.FC = () => {
  const [searchParams] = useSearchParams();
  const q = searchParams.get('q') || '';
  const category = searchParams.get('category') || '';
  const language = searchParams.get('language') || '';
  const section = searchParams.get('section') || '';

  const { data, isLoading, error } = useQuery({
    queryKey: ['search', q, category, language, section],
    queryFn: () => catalog.search({ q, category, language, section }).then(res => res.data),
    enabled: !!q || !!category || !!language || !!section,
  });

  const results = data?.results || [];
  const total = data?.total || 0;

  if (isLoading) {
    return (
      <div className="loading-container">
        <div className="loader">Searching...</div>
      </div>
    );
  }

  return (
    <div className="viewer-container">
      <header className="viewer-header">
        <div className="header-content">
          <Link to="/" className="logo-link">
            <img 
              src="/peblo-tv-logo.png" 
              alt="Peblo TV" 
              className="logo-image"
            />
          </Link>
          <nav>
            <Link to="/">Home</Link>
          </nav>
        </div>
      </header>

      <div className="search-page">
        <h2>Search Results</h2>
        {q && <p className="subtitle">Showing results for: <strong>"{q}"</strong></p>}
        <p className="subtitle">{total} results found</p>

        {results.length === 0 ? (
          <div className="empty-state">
            <h3>No results found</h3>
            <p>Try adjusting your search terms or filters</p>
            <Link to="/" className="back-link">← Back to Home</Link>
          </div>
        ) : (
          <div className="search-grid">
            {results.map((result: any) => (
              <Link to={`/show/${result.show_slug}`} key={result.id} className="result-card">
                <div className="result-image">
                  {result.artwork?.poster ? (
                    <img 
                      src={`http://localhost:8000${result.artwork.poster.url}`}
                      alt={result.title}
                      onError={(e) => {
                        (e.target as HTMLImageElement).src = 'https://via.placeholder.com/220x280/2a2a3a/888?text=No+Image';
                      }}
                    />
                  ) : (
                    <div className="no-image">No Image</div>
                  )}
                </div>
                <div className="result-info">
                  <h3>{result.title}</h3>
                  <p className="show-name">{result.show_title}</p>
                  <p className="show-name" style={{fontSize: '12px', color: '#8996a6'}}>
                    Season {result.season_number} · Episode {result.episode_number}
                  </p>
                </div>
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default Search;