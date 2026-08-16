import React from 'react';
import { useParams, Link } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { catalog } from '../services/api';

const ShowDetail: React.FC = () => {
  const { slug } = useParams<{ slug: string }>();
  
  const { data, isLoading, error } = useQuery({
    queryKey: ['show', slug],
    queryFn: () => catalog.getShow(slug!).then(res => res.data),
    enabled: !!slug,
  });

  if (isLoading) {
    return (
      <div className="loading-container">
        <div className="loader">Loading show...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="error-container">
        <h2>Show not found</h2>
        <Link to="/" className="back-link">← Back to Home</Link>
      </div>
    );
  }

  const show = data;

  // Function to group episodes by content_group (language variants)
  const groupEpisodes = (episodes: any[]) => {
    const groups: any = {};
    episodes?.forEach((ep: any) => {
      const key = ep.content_group || `ep_${ep.episode_number}`;
      if (!groups[key]) {
        groups[key] = {
          episode_number: ep.episode_number,
          title: ep.title,
          synopsis: ep.synopsis,
          duration_seconds: ep.duration_seconds,
          artwork: ep.artwork,
          languages: [],
          content_group: ep.content_group,
          episode_ids: []
        };
      }
      const lang = ep.languages?.[0]?.language || ep.language;
      if (lang && !groups[key].languages.includes(lang)) {
        groups[key].languages.push(lang);
      }
      groups[key].episode_ids.push(ep.id);
    });
    return Object.values(groups);
  };

  // Get artwork from first non-trailer season
  const firstSeason = show?.seasons?.find((s: any) => s.season_number !== 0);
  const firstEpisode = firstSeason?.episodes?.[0];
  const posterArtwork = firstEpisode?.artwork?.poster || firstEpisode?.artwork?.banner;

  return (
    <div className="viewer-container">
      {/* Header - Same as Home */}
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

      {/* Show Detail Hero - Glass themed */}
      <div className="show-detail-hero">
        <div className="show-detail-container">
          <div className="show-detail-poster">
            {posterArtwork ? (
              <img 
                src={`http://localhost:8000${posterArtwork.url}`}
                alt={show?.title}
                onError={(e) => {
                  (e.target as HTMLImageElement).src = 'https://via.placeholder.com/320x450/2a2a3a/888?text=No+Image';
                }}
              />
            ) : (
              <div className="no-image">No Image</div>
            )}
          </div>
          <div className="show-detail-info">
            <h1>{show?.title}</h1>
            <p className="synopsis">{show?.synopsis}</p>
            <div className="show-detail-meta">
              <span><strong>Section:</strong> {show?.section}</span>
              <span><strong>Seasons:</strong> {show?.seasons?.filter((s: any) => s.season_number !== 0).length || 0}</span>
            </div>
          </div>
        </div>
      </div>

      {/* Seasons and Episodes - Glass themed */}
      <div className="show-episodes">
        {show?.seasons?.map((season: any) => {
          // Skip Season 0 (trailers) for normal viewing
          if (season.season_number === 0) {
            return null;
          }
          
          const groupedEpisodes = groupEpisodes(season.episodes);
          
          return (
            <div key={season.season_number} className="season-block">
              <h2>{season.title}</h2>
              <div className="episodes-grid">
                {groupedEpisodes.map((episode: any) => {
                  const thumbnail = episode.artwork?.thumbnail || episode.artwork?.poster;
                  
                  return (
                    <div key={episode.content_group || episode.episode_number} className="episode-card">
                      <div className="episode-thumb">
                        {thumbnail ? (
                          <img 
                            src={`http://localhost:8000${thumbnail.url}`}
                            alt={episode.title}
                            onError={(e) => {
                              (e.target as HTMLImageElement).src = 'https://via.placeholder.com/180x100/2a2a3a/888?text=No+Thumb';
                            }}
                          />
                        ) : (
                          <div className="no-image">No Thumbnail</div>
                        )}
                      </div>
                      <div className="episode-info">
                        <span className="ep-number">Episode {episode.episode_number}</span>
                        <h4>{episode.title}</h4>
                        <p className="ep-desc">{episode.synopsis?.substring(0, 80)}...</p>
                        <div className="ep-meta">
                          <span>{Math.floor(episode.duration_seconds / 60)}m</span>
                          {episode.languages && episode.languages.length > 0 && (
                            <span className="language-badge">
                              {episode.languages.join(' · ')}
                            </span>
                          )}
                        </div>
                      </div>
                    </div>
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

export default ShowDetail;