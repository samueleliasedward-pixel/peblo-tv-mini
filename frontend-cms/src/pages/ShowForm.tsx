import React, { useState, useEffect } from 'react';
import { useNavigate, useParams, Link } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { admin } from '../services/api';

interface ShowFormData {
  title: string;
  slug: string;
  synopsis: string;
  section: string;
  status: string;
}

const ShowForm: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const isEdit = !!id;

  const [formData, setFormData] = useState<ShowFormData>({
    title: '',
    slug: '',
    synopsis: '',
    section: '',
    status: 'draft'
  });

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  // Fetch show data if editing
  const { data: showData, isLoading } = useQuery({
    queryKey: ['show', id],
    queryFn: () => admin.getShows().then(res => res.data.find((s: any) => s.id === parseInt(id!))),
    enabled: !!id,
  });

  useEffect(() => {
    if (showData) {
      setFormData({
        title: showData.title || '',
        slug: showData.slug || '',
        synopsis: showData.synopsis || '',
        section: showData.section || '',
        status: showData.status || 'draft'
      });
    }
  }, [showData]);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      let response;
      if (isEdit) {
        response = await admin.updateShow(parseInt(id!), formData);
      } else {
        response = await admin.createShow(formData);
      }
      
      if (response.status === 200 || response.status === 201) {
        queryClient.invalidateQueries({ queryKey: ['shows'] });
        navigate('/shows');
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to save show');
    } finally {
      setLoading(false);
    }
  };

  if (isLoading) return <div className="loading">Loading...</div>;

  return (
    <div className="cms-container">
      <header className="cms-header">
        <h1>Peblo CMS</h1>
        <nav>
          <Link to="/shows">Shows</Link>
          <Link to="/publish">Publish</Link>
        </nav>
      </header>

      <div className="content">
        <div className="toolbar">
          <Link to="/shows" className="btn-secondary">← Back to Shows</Link>
          <h2>{isEdit ? 'Edit Show' : 'Create New Show'}</h2>
        </div>

        {error && <div className="error">{error}</div>}

        <form onSubmit={handleSubmit} className="show-form">
          <div className="form-group">
            <label>Title *</label>
            <input
              type="text"
              name="title"
              value={formData.title}
              onChange={handleChange}
              required
              placeholder="Enter show title"
            />
          </div>

          <div className="form-group">
            <label>Slug *</label>
            <input
              type="text"
              name="slug"
              value={formData.slug}
              onChange={handleChange}
              required
              placeholder="enter-show-slug"
            />
            <small>URL-friendly identifier (e.g., motis-many-lives)</small>
          </div>

          <div className="form-group">
            <label>Synopsis</label>
            <textarea
              name="synopsis"
              value={formData.synopsis}
              onChange={handleChange}
              rows={4}
              placeholder="Enter show description"
            />
          </div>

          <div className="form-group">
            <label>Section *</label>
            <select
              name="section"
              value={formData.section}
              onChange={handleChange}
              required
            >
              <option value="">Select a section</option>
              <option value="featured">Featured</option>
              <option value="series">Series</option>
              <option value="minisodes">Minisodes</option>
              <option value="songs">Songs</option>
            </select>
          </div>

          <div className="form-group">
            <label>Status</label>
            <select
              name="status"
              value={formData.status}
              onChange={handleChange}
            >
              <option value="draft">Draft</option>
              <option value="published">Published</option>
              <option value="archived">Archived</option>
            </select>
          </div>

          <div className="form-actions">
            <button
              type="submit"
              className="btn-primary"
              disabled={loading}
            >
              {loading ? 'Saving...' : (isEdit ? 'Update Show' : 'Create Show')}
            </button>
            <Link to="/shows" className="btn-secondary">Cancel</Link>
          </div>
        </form>
      </div>
    </div>
  );
};

export default ShowForm;