import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { useState, useEffect } from 'react';
import Login from './pages/Login';
import Shows from './pages/Shows';
import ShowForm from './pages/ShowForm';
import ShowDetail from './pages/ShowDetail';
import Publish from './pages/Publish';
import './App.css';

const queryClient = new QueryClient();

function PrivateRoute({ children }: { children: React.ReactNode }) {
  const token = localStorage.getItem('token');
  if (!token) {
    return <Navigate to="/login" />;
  }
  return <>{children}</>;
}

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <div className="app">
          <Routes>
            <Route path="/login" element={<Login />} />
            <Route
              path="/"
              element={
                <PrivateRoute>
                  <Navigate to="/shows" />
                </PrivateRoute>
              }
            />
            <Route
              path="/shows"
              element={
                <PrivateRoute>
                  <Shows />
                </PrivateRoute>
              }
            />
            <Route
              path="/shows/new"
              element={
                <PrivateRoute>
                  <ShowForm />
                </PrivateRoute>
              }
            />
            <Route
              path="/shows/:id"
              element={
                <PrivateRoute>
                  <ShowForm />
                </PrivateRoute>
              }
            />
            <Route
              path="/publish"
              element={
                <PrivateRoute>
                  <Publish />
                </PrivateRoute>
              }
            />
          </Routes>
        </div>
      </BrowserRouter>
    </QueryClientProvider>
  );
}

export default App;