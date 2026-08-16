import React, { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { catalog } from '../services/api';

const Home: React.FC = () => {
  const [searchQuery, setSearchQuery] = useState('');
  
  const { data, isLoading, error } = useQuery({
    queryKey: ['catalogue'],
    queryFn: () => catalog.getCatalogue().then(res => res.data),
  });

  if (isLoading) {
    return (
      <div className="loading-container">
        <div className="loader">Loading...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="error-container">
        <h2>Something went wrong</h2>
        <p>Please try again later</p>
      </div>
    );
  }

  const catalogue = data;
  const sections = catalogue?.sections || [];

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      window.location.href = `/search?q=${encodeURIComponent(searchQuery)}`;
    }
  };

  // Find hero show with banner
  const getHeroShow = () => {
    for (const section of sections) {
      for (const show of section.shows || []) {
        for (const season of show.seasons || []) {
          for (const episode of season.episodes || []) {
            if (episode.artwork?.banner) {
              return { show, episode };
            }
          }
        }
      }
    }
    if (sections.length > 0 && sections[0].shows?.length > 0) {
      const show = sections[0].shows[0];
      const season = show.seasons?.[0];
      const episode = season?.episodes?.[0];
      return { show, episode };
    }
    return null;
  };

  const hero = getHeroShow();

  // Get section order
  const sectionOrder = ['featured', 'series', 'minisodes', 'songs'];
  const sortedSections = [...sections].sort((a, b) => {
    return sectionOrder.indexOf(a.name) - sectionOrder.indexOf(b.name);
  });

  return (
    <div className="viewer-container">
      {/* Header */}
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
            <Link to="/" className="active">Home</Link>
            <form onSubmit={handleSearch} className="search-form">
              <input
                type="text"
                placeholder="Search shows..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
              />
              <button type="submit">Search</button>
            </form>
          </nav>
        </div>
      </header>

      {/* Hero */}
      {hero && (
        <section className="hero-section">
          <div className="hero-container">
            <div className="hero-card">
              <div 
                className="hero-image"
                style={{
                  backgroundImage: `url(http://localhost:8000${hero.episode?.artwork?.banner?.url || ''})`
                }}
              />
              <div className="hero-overlay" />
              <div className="hero-content">
                <span className="hero-label">Featured</span>
                <h1 className="hero-title">{hero.show.title}</h1>
                <p className="hero-description">{hero.show.synopsis}</p>
                <div className="hero-actions">
                  <Link to={`/show/${hero.show.slug}`} className="hero-btn-primary">
                    Watch Now
                  </Link>
                  <Link to={`/show/${hero.show.slug}`} className="hero-btn-secondary">
                    More Info
                  </Link>
                </div>
              </div>
            </div>
          </div>
        </section>
      )}

      {/* Content Sections */}
      <div className="content-sections">
        {sortedSections.map((section: any) => {
          if (!section.shows || section.shows.length === 0) return null;
          
          // Skip featured section if it's the hero
          if (section.name === 'featured' && hero) return null;
          
          return (
            <div key={section.name} className="section-block">
              <div className="section-header">
                <h2 className="section-title">
                  {section.name.charAt(0).toUpperCase() + section.name.slice(1)}
                  <span className="accent-line"></span>
                </h2>
                <Link to={`/search?section=${section.name}`} className="section-view-all">
                  View All
                </Link>
              </div>
              <div className="cards-scroll">
                {section.shows.map((show: any) => {
                  const firstSeason = show.seasons?.find((s: any) => s.season_number !== 0);
                  const firstEpisode = firstSeason?.episodes?.[0];
                  const artwork = firstEpisode?.artwork?.poster || firstEpisode?.artwork?.thumbnail;
                  const imageUrl = artwork ? `http://localhost:8000${artwork.url}` : '';
                  
                  return (
                    <Link to={`/show/${show.slug}`} key={show.id} className="show-card">
                      <div className="show-card-image">
                        {imageUrl ? (
                          <img 
                            src={imageUrl}
                            alt={show.title}
                            onError={(e) => {
                              (e.target as HTMLImageElement).style.display = 'none';
                              const parent = e.target.parentElement;
                              if (parent) {
                                parent.innerHTML = '<div class="no-image">No Image</div>';
                              }
                            }}
                          />
                        ) : (
                          <div className="no-image">No Image</div>
                        )}
                      </div>
                      <div className="show-card-info">
                        <h3>{show.title}</h3>
                        <span className="show-card-tag">{section.name}</span>
                      </div>
                    </Link>
                  );
                })}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

export default Home;