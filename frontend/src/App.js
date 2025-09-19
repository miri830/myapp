import React, { useState, useEffect } from "react";
import "./App.css";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import axios from "axios";
import { Button } from "./components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "./components/ui/card";
import { Input } from "./components/ui/input";
import { Label } from "./components/ui/label";
import { Badge } from "./components/ui/badge";
import { Alert, AlertDescription } from "./components/ui/alert";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "./components/ui/tabs";
import { toast } from "sonner";
import { Toaster } from "./components/ui/sonner";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Context for authentication
const AuthContext = React.createContext();

const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(localStorage.getItem('token'));

  useEffect(() => {
    if (token) {
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
      fetchUser();
    }
  }, [token]);

  const fetchUser = async () => {
    try {
      const response = await axios.get(`${API}/auth/me`);
      setUser(response.data);
    } catch (error) {
      logout();
    }
  };

  const login = (newToken, userData) => {
    localStorage.setItem('token', newToken);
    setToken(newToken);
    setUser(userData);
    axios.defaults.headers.common['Authorization'] = `Bearer ${newToken}`;
  };

  const logout = () => {
    localStorage.removeItem('token');
    setToken(null);
    setUser(null);
    delete axios.defaults.headers.common['Authorization'];
  };

  return (
    <AuthContext.Provider value={{ user, login, logout, isAuthenticated: !!user }}>
      {children}
    </AuthContext.Provider>
  );
};

const useAuth = () => {
  const context = React.useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return context;
};

// Login Component
const Login = () => {
  const [formData, setFormData] = useState({ email: '', password: '' });
  const [isLoading, setIsLoading] = useState(false);
  const [isRegister, setIsRegister] = useState(false);
  const { login } = useAuth();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);

    try {
      const endpoint = isRegister ? '/auth/register' : '/auth/login';
      const response = await axios.post(`${API}${endpoint}`, formData);
      
      login(response.data.access_token, response.data.user);
      toast.success(response.data.message);
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Xəta baş verdi');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-purple-50">
      <Card className="w-full max-w-md shadow-xl">
        <CardHeader className="text-center">
          <CardTitle className="text-2xl font-bold text-gray-800">
            Python Test Saytı
          </CardTitle>
          <CardDescription>
            {isRegister ? 'Yeni hesab yaradın' : 'Hesabınıza daxil olun'}
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-4">
            {isRegister && (
              <div>
                <Label htmlFor="name">Ad Soyad</Label>
                <Input
                  id="name"
                  type="text"
                  value={formData.name || ''}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  required={isRegister}
                />
              </div>
            )}
            <div>
              <Label htmlFor="email">Email</Label>
              <Input
                id="email"
                type="email"
                value={formData.email}
                onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                required
              />
            </div>
            <div>
              <Label htmlFor="password">Şifrə</Label>
              <Input
                id="password"
                type="password"
                value={formData.password}
                onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                required
              />
            </div>
            <Button type="submit" className="w-full" disabled={isLoading}>
              {isLoading ? 'Gözləyin...' : (isRegister ? 'Qeydiyyat' : 'Daxil ol')}
            </Button>
          </form>
          <div className="mt-4 text-center">
            <Button
              variant="link"
              onClick={() => setIsRegister(!isRegister)}
            >
              {isRegister ? 'Artıq hesabınız var? Daxil olun' : 'Hesabınız yoxdur? Qeydiyyat'}
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

// Dashboard Component
const Dashboard = () => {
  const { user, logout } = useAuth();
  const [testCategories] = useState([
    { key: 'python_syntax', name: 'Python Sintaksisi', description: 'Python dil qaydaları və sintaksis' },
    { key: 'algorithms', name: 'Alqoritmlər', description: 'Proqramlaşdırma alqoritmləri' },
    { key: 'oop', name: 'OOP', description: 'Obyekt-yönümlü proqramlaşdırma' },
    { key: 'data_structures', name: 'Məlumat Strukturları', description: 'List, dict, set və s.' }
  ]);

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-purple-50">
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 py-4 flex justify-between items-center">
          <h1 className="text-2xl font-bold text-gray-800">Python Test Saytı</h1>
          <div className="flex items-center gap-4">
            <span className="text-gray-600">Xoş gəlmisiniz, {user?.name}</span>
            {user?.role === 'admin' && (
              <Badge variant="secondary">Admin</Badge>
            )}
            <Button variant="outline" onClick={logout}>
              Çıxış
            </Button>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-8">
        {user?.role === 'admin' ? (
          <AdminPanel />
        ) : (
          <UserDashboard categories={testCategories} />
        )}
      </main>
    </div>
  );
};

// User Dashboard
const UserDashboard = ({ categories }) => {
  return (
    <div>
      <div className="mb-8">
        <h2 className="text-3xl font-bold text-gray-800 mb-2">Test Kateqoriyaları</h2>
        <p className="text-gray-600">Proqramlaşdırma biliklərinizi yoxlayın</p>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {categories.map((category) => (
          <Card key={category.key} className="hover:shadow-lg transition-shadow cursor-pointer">
            <CardHeader>
              <CardTitle className="text-xl text-blue-700">{category.name}</CardTitle>
              <CardDescription>{category.description}</CardDescription>
            </CardHeader>
            <CardContent>
              <TestButton category={category} />
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
};

// Test Button Component
const TestButton = ({ category }) => {
  const [isStarting, setIsStarting] = useState(false);
  
  const startTest = async () => {
    setIsStarting(true);
    try {
      const response = await axios.get(`${API}/test/start/${category.key}`);
      // Store test data in sessionStorage
      sessionStorage.setItem('currentTest', JSON.stringify({
        category: category.key,
        categoryName: category.name,
        questions: response.data.questions
      }));
      // Navigate to test page
      window.location.href = `/test/${category.key}`;
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Test başladıla bilmədi');
      setIsStarting(false);
    }
  };

  return (
    <Button 
      className="w-full"
      onClick={startTest}
      disabled={isStarting}
    >
      {isStarting ? 'Başlayır...' : 'Testi Başla'}
    </Button>
  );
};

// Admin Panel
const AdminPanel = () => {
  const [users, setUsers] = useState([]);
  const [statistics, setStatistics] = useState(null);

  useEffect(() => {
    fetchUsers();
    fetchStatistics();
  }, []);

  const fetchUsers = async () => {
    try {
      const response = await axios.get(`${API}/admin/users`);
      setUsers(response.data);
    } catch (error) {
      toast.error('İstifadəçilər yüklənə bilmədi');
    }
  };

  const fetchStatistics = async () => {
    try {
      const response = await axios.get(`${API}/admin/statistics`);
      setStatistics(response.data);
    } catch (error) {
      toast.error('Statistikalar yüklənə bilmədi');
    }
  };

  return (
    <div>
      <div className="mb-8">
        <h2 className="text-3xl font-bold text-gray-800 mb-2">Admin Panel</h2>
        <p className="text-gray-600">Sistem idarəçiliyi</p>
      </div>

      <Tabs defaultValue="stats" className="space-y-6">
        <TabsList>
          <TabsTrigger value="stats">Statistikalar</TabsTrigger>
          <TabsTrigger value="users">İstifadəçilər</TabsTrigger>
          <TabsTrigger value="questions">Suallar</TabsTrigger>
        </TabsList>

        <TabsContent value="stats" className="space-y-6">
          {statistics && (
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <Card>
                <CardHeader>
                  <CardTitle>Ümumi İstifadəçilər</CardTitle>
                </CardHeader>
                <CardContent>
                  <p className="text-3xl font-bold text-blue-600">{statistics.total_users}</p>
                </CardContent>
              </Card>
              <Card>
                <CardHeader>
                  <CardTitle>Ümumi Testlər</CardTitle>
                </CardHeader>
                <CardContent>
                  <p className="text-3xl font-bold text-green-600">{statistics.total_tests}</p>
                </CardContent>
              </Card>
              <Card>
                <CardHeader>
                  <CardTitle>Ümumi Suallar</CardTitle>
                </CardHeader>
                <CardContent>
                  <p className="text-3xl font-bold text-purple-600">{statistics.total_questions}</p>
                </CardContent>
              </Card>
            </div>
          )}
        </TabsContent>

        <TabsContent value="users" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Qeydiyyatlı İstifadəçilər</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {users.map((user) => (
                  <div key={user.id} className="flex justify-between items-center p-4 border rounded-lg">
                    <div>
                      <p className="font-semibold">{user.name}</p>
                      <p className="text-gray-600">{user.email}</p>
                      <p className="text-sm text-gray-500">
                        Qeydiyyat: {new Date(user.created_at).toLocaleDateString('az-AZ')}
                      </p>
                    </div>
                    <Badge variant={user.role === 'admin' ? 'default' : 'secondary'}>
                      {user.role === 'admin' ? 'Admin' : 'İstifadəçi'}
                    </Badge>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="questions" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Sual İdarəçiliyi</CardTitle>
              <CardDescription>Tezliklə əlavə olunacaq</CardDescription>
            </CardHeader>
            <CardContent>
              <Alert>
                <AlertDescription>
                  Sual əlavə etmə və redaktə etmə funksiyası hazırlanır
                </AlertDescription>
              </Alert>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
};

// Main App
function App() {
  const { isAuthenticated } = useAuth();

  return (
    <div className="App">
      <Toaster />
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={!isAuthenticated ? <Login /> : <Navigate to="/" />} />
          <Route path="/" element={isAuthenticated ? <Dashboard /> : <Navigate to="/login" />} />
          <Route path="*" element={<Navigate to="/" />} />
        </Routes>
      </BrowserRouter>
    </div>
  );
}

export default function AppWithAuth() {
  return (
    <AuthProvider>
      <App />
    </AuthProvider>
  );
}