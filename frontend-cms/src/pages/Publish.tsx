import React, { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { admin } from '../services/api';

const Publish: React.FC = () => {
  const [publishing, setPublishing] = useState(false);
  const queryClient = useQueryClient();

  // Get validation report
  const { data: validation, isLoading: validationLoading } = useQuery({
    queryKey: ['validation'],
    queryFn: () => admin.getValidationReport().then(res => res.data),
  });

  // Get publish runs
  const { data: runs, isLoading: runsLoading } = useQuery({
    queryKey: ['publish-runs'],
    queryFn: () => admin.getPublishRuns().then(res => res.data),
  });

  // Publish mutation
  const publishMutation = useMutation({
    mutationFn: () => admin.publish(),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['publish-runs'] });
      setPublishing(false);
    },
    onError: () => setPublishing(false),
  });

  const handlePublish = () => {
    setPublishing(true);
    publishMutation.mutate();
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    window.location.href = '/login';
  };

  const hasBlockingIssues = validation?.blocking?.length > 0;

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
        <h2>Publish Catalogue</h2>

        <div className="publish-section">
          <div className="validation-report">
            <h3>Validation Report</h3>
            {validationLoading ? (
              <p>Loading validation...</p>
            ) : (
              <>
                <div className="validation-summary">
                  <p>Total Episodes: {validation?.summary?.total_episodes || 0}</p>
                  <p>Published: {validation?.summary?.published_episodes || 0}</p>
                  <p>Draft: {validation?.summary?.draft_episodes || 0}</p>
                  <p className={hasBlockingIssues ? 'error-text' : 'success-text'}>
                    Issues: {validation?.summary?.episodes_with_issues || 0}
                  </p>
                </div>

                {hasBlockingIssues && (
                  <div className="blocking-issues">
                    <h4>❌ Blocking Issues:</h4>
                    <ul>
                      {validation.blocking.map((issue: any, index: number) => (
                        <li key={index}>
                          <strong>{issue.show_title}</strong> - {issue.issue}
                          <br />
                          <span className="issue-detail">{issue.details}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {validation?.warnings?.length > 0 && (
                  <div className="warnings">
                    <h4>⚠️ Warnings:</h4>
                    <ul>
                      {validation.warnings.map((warning: any, index: number) => (
                        <li key={index}>{warning.issue}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </>
            )}
          </div>

          <button
            className="btn-publish"
            onClick={handlePublish}
            disabled={hasBlockingIssues || publishing}
          >
            {publishing ? 'Publishing...' : 'Publish Catalogue'}
          </button>

          {hasBlockingIssues && (
            <p className="blocked-message">
              ⛔ Publishing blocked. Please fix the issues above.
            </p>
          )}
        </div>

        <div className="publish-history">
          <h3>Publish History</h3>
          {runsLoading ? (
            <p>Loading history...</p>
          ) : (
            <table>
              <thead>
                <tr>
                  <th>Run ID</th>
                  <th>Status</th>
                  <th>Shows</th>
                  <th>Episodes</th>
                  <th>Triggered By</th>
                  <th>Time</th>
                </tr>
              </thead>
              <tbody>
                {runs?.runs?.map((run: any) => (
                  <tr key={run.id}>
                    <td>#{run.id}</td>
                    <td className={`status-${run.status}`}>{run.status}</td>
                    <td>{run.shows_count}</td>
                    <td>{run.episodes_count}</td>
                    <td>{run.triggered_by}</td>
                    <td>{new Date(run.started_at).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </div>
  );
};

export default Publish;