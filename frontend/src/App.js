import "@/App.css";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { ThemeProvider } from "@/context/ThemeContext";
import { AuthProvider } from "@/context/AuthContext";
import { Layout } from "@/components/Layout";
import { ProtectedRoute } from "@/components/ProtectedRoute";

import Home from "@/pages/Home";
import Latest from "@/pages/Latest";
import Discoveries from "@/pages/Discoveries";
import Explained from "@/pages/Explained";
import Trending from "@/pages/Trending";
import Topics from "@/pages/Topics";
import CategoryPage from "@/pages/CategoryPage";
import ArticlePage from "@/pages/ArticlePage";
import SearchPage from "@/pages/SearchPage";
import Sources from "@/pages/Sources";
import About from "@/pages/About";
import Contact from "@/pages/Contact";
import AdminLogin from "@/pages/admin/AdminLogin";
import AdminDashboard from "@/pages/admin/AdminDashboard";

function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            {/* Admin (no public chrome) */}
            <Route path="/admin/login" element={<AdminLogin />} />
            <Route path="/admin" element={<ProtectedRoute><AdminDashboard /></ProtectedRoute>} />

            {/* Public */}
            <Route path="/*" element={
              <Layout>
                <Routes>
                  <Route path="/" element={<Home />} />
                  <Route path="/latest" element={<Latest />} />
                  <Route path="/discoveries" element={<Discoveries />} />
                  <Route path="/discoveries/:slug" element={<ArticlePage />} />
                  <Route path="/explained" element={<Explained />} />
                  <Route path="/explained/:slug" element={<ArticlePage />} />
                  <Route path="/trending" element={<Trending />} />
                  <Route path="/topics" element={<Topics />} />
                  <Route path="/science/:slug" element={<CategoryPage />} />
                  <Route path="/search" element={<SearchPage />} />
                  <Route path="/sources" element={<Sources />} />
                  <Route path="/about" element={<About />} />
                  <Route path="/contact" element={<Contact />} />
                </Routes>
              </Layout>
            } />
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </ThemeProvider>
  );
}

export default App;
