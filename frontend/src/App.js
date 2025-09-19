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
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (token) {
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
      fetchUser();
    } else {
      setLoading(false);
    }
  }, [token]);

  const fetchUser = async () => {
    try {
      const response = await axios.get(`${API}/auth/me`);
      setUser(response.data);
    } catch (error) {
      console.error('Auth error:', error);
      logout();
    } finally {
      setLoading(false);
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

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="spinner mb-4"></div>
          <p>Yüklənir...</p>
        </div>
      </div>
    );
  }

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
      // Navigate to test page using window.location.href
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

// Test Page Component
const TestPage = () => {
  const [testData, setTestData] = useState(null);
  const [currentQuestion, setCurrentQuestion] = useState(0);
  const [answers, setAnswers] = useState({});
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [showResult, setShowResult] = useState(false);
  const [result, setResult] = useState(null);
  const { isAuthenticated } = useAuth();

  useEffect(() => {
    // Check authentication first
    if (!isAuthenticated) {
      window.location.href = '/login';
      return;
    }

    const storedTest = sessionStorage.getItem('currentTest');
    if (storedTest) {
      const test = JSON.parse(storedTest);
      setTestData(test);
      // Initialize answers
      const initialAnswers = {};
      test.questions.forEach((q, index) => {
        initialAnswers[index] = '';
      });
      setAnswers(initialAnswers);
    } else {
      // Redirect if no test data
      toast.error('Test məlumatları tapılmadı');
      setTimeout(() => {
        window.location.href = '/';
      }, 1000);
    }
  }, [isAuthenticated]);

  const handleAnswerChange = (questionIndex, answer) => {
    setAnswers(prev => ({
      ...prev,
      [questionIndex]: answer
    }));
  };

  const goToNext = () => {
    if (currentQuestion < testData.questions.length - 1) {
      setCurrentQuestion(currentQuestion + 1);
    }
  };

  const goToPrevious = () => {
    if (currentQuestion > 0) {
      setCurrentQuestion(currentQuestion - 1);
    }
  };

  const submitTest = async () => {
    setIsSubmitting(true);
    try {
      const answerArray = testData.questions.map((_, index) => answers[index] || 'A');
      
      const response = await axios.post(`${API}/test/submit`, {
        category: testData.category,
        answers: answerArray
      });
      
      setResult(response.data);
      setShowResult(true);
      sessionStorage.removeItem('currentTest');
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Test təqdim edilə bilmədi');
    } finally {
      setIsSubmitting(false);
    }
  };

  const restartTest = () => {
    window.location.href = '/';
  };

  if (!isAuthenticated) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <p>Girişə yönləndirilirsiniz...</p>
        </div>
      </div>
    );
  }

  if (!testData) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="spinner mb-4"></div>
          <p>Test yüklənir...</p>
        </div>
      </div>
    );
  }

  if (showResult) {
    return <TestResult result={result} onRestart={restartTest} />;
  }

  const currentQ = testData.questions[currentQuestion];
  const progress = ((currentQuestion + 1) / testData.questions.length) * 100;

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-purple-50">
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-4xl mx-auto px-4 py-4">
          <div className="flex justify-between items-center">
            <h1 className="text-xl font-bold text-gray-800">{testData.categoryName}</h1>
            <div className="text-sm text-gray-600">
              Sual {currentQuestion + 1} / {testData.questions.length}
            </div>
          </div>
          <div className="mt-2 w-full bg-gray-200 rounded-full h-2">
            <div 
              className="bg-blue-600 h-2 rounded-full transition-all duration-300"
              style={{ width: `${progress}%` }}
            ></div>
          </div>
        </div>
      </header>

      <main className="max-w-4xl mx-auto px-4 py-8">
        <Card className="mb-6">
          <CardHeader>
            <CardTitle className="text-lg">
              {currentQ.question_text}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {['A', 'B', 'C', 'D'].map((option) => (
                <label
                  key={option}
                  className={`flex items-center p-4 border-2 rounded-lg cursor-pointer transition-all ${
                    answers[currentQuestion] === option
                      ? 'border-blue-500 bg-blue-50'
                      : 'border-gray-200 hover:border-gray-300'
                  }`}
                >
                  <input
                    type="radio"
                    name={`question-${currentQuestion}`}
                    value={option}
                    checked={answers[currentQuestion] === option}
                    onChange={(e) => handleAnswerChange(currentQuestion, e.target.value)}
                    className="sr-only"
                  />
                  <div className={`w-5 h-5 rounded-full border-2 mr-3 flex items-center justify-center ${
                    answers[currentQuestion] === option
                      ? 'border-blue-500 bg-blue-500'
                      : 'border-gray-300'
                  }`}>
                    {answers[currentQuestion] === option && (
                      <div className="w-2 h-2 rounded-full bg-white"></div>
                    )}
                  </div>
                  <span className="font-medium text-gray-700 mr-3">{option}.</span>
                  <span className="text-gray-800">{currentQ[`option_${option.toLowerCase()}`]}</span>
                </label>
              ))}
            </div>
          </CardContent>
        </Card>

        <div className="flex justify-between items-center">
          <Button 
            variant="outline" 
            onClick={goToPrevious}
            disabled={currentQuestion === 0}
          >
            Əvvəlki
          </Button>
          
          <div className="flex gap-2">
            {testData.questions.map((_, index) => (
              <button
                key={index}
                onClick={() => setCurrentQuestion(index)}
                className={`w-8 h-8 rounded-full text-sm font-medium transition-all ${
                  index === currentQuestion
                    ? 'bg-blue-600 text-white'
                    : answers[index]
                    ? 'bg-green-200 text-green-800'
                    : 'bg-gray-200 text-gray-600'
                }`}
              >
                {index + 1}
              </button>
            ))}
          </div>

          {currentQuestion === testData.questions.length - 1 ? (
            <Button 
              onClick={submitTest}
              disabled={isSubmitting}
              className="bg-green-600 hover:bg-green-700"
            >
              {isSubmitting ? 'Təqdim edilir...' : 'Testi Bitir'}
            </Button>
          ) : (
            <Button 
              onClick={goToNext}
              disabled={currentQuestion === testData.questions.length - 1}
            >
              Növbəti
            </Button>
          )}
        </div>
      </main>
    </div>
  );
};

// Test Result Component
const TestResult = ({ result, onRestart }) => {
  const getScoreColor = (percentage) => {
    if (percentage >= 80) return 'text-green-600';
    if (percentage >= 60) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getScoreMessage = (percentage) => {
    if (percentage >= 80) return 'Əla nəticə! 🎉';
    if (percentage >= 60) return 'Yaxşı nəticə! 👍';
    if (percentage >= 40) return 'Orta nəticə 📚';
    return 'Daha çox çalışmalısınız 💪';
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-purple-50 p-4">
      <div className="max-w-4xl mx-auto">
        <Card className="mb-6">
          <CardHeader className="text-center">
            <CardTitle className="text-3xl mb-2">Test Nəticəsi</CardTitle>
            <div className={`text-5xl font-bold ${getScoreColor(result.percentage)}`}>
              {result.percentage}%
            </div>
            <p className="text-xl text-gray-600 mt-2">
              {result.score} / {result.total} doğru cavab
            </p>
            <p className="text-lg mt-2">
              {getScoreMessage(result.percentage)}
            </p>
          </CardHeader>
          <CardContent className="text-center">
            <Button onClick={onRestart} className="bg-blue-600 hover:bg-blue-700">
              Ana səhifəyə qayıt
            </Button>
          </CardContent>
        </Card>

        <div className="space-y-4">
          {result.results.map((item, index) => (
            <Card key={index} className={`border-l-4 ${
              item.is_correct ? 'border-green-500 bg-green-50' : 'border-red-500 bg-red-50'
            }`}>
              <CardHeader>
                <div className="flex justify-between items-start">
                  <CardTitle className="text-lg">
                    Sual {index + 1}: {item.question}
                  </CardTitle>
                  <Badge variant={item.is_correct ? 'default' : 'destructive'}>
                    {item.is_correct ? 'Doğru' : 'Yanlış'}
                  </Badge>
                </div>
              </CardHeader>
              <CardContent>
                <div className="space-y-2 text-sm">
                  <p><strong>A.</strong> {item.option_a}</p>
                  <p><strong>B.</strong> {item.option_b}</p>
                  <p><strong>C.</strong> {item.option_c}</p>
                  <p><strong>D.</strong> {item.option_d}</p>
                </div>
                <div className="mt-4 space-y-2">
                  <div className="flex gap-4">
                    <span className="text-red-600">
                      <strong>Sizin cavabınız:</strong> {item.user_answer}
                    </span>
                    <span className="text-green-600">
                      <strong>Doğru cavab:</strong> {item.correct_answer}
                    </span>
                  </div>
                  {item.explanation && (
                    <div className="mt-2 p-3 bg-blue-50 rounded-lg">
                      <strong>İzahat:</strong> {item.explanation}
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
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
          <Route path="/test/:category" element={isAuthenticated ? <TestPage /> : <Navigate to="/login" />} />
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