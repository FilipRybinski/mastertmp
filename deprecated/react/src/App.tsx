import {
  BrowserRouter as Router,
  Routes,
  Route,
} from "react-router-dom";
import Navigation from "./components/Navigation";
import Home from "./pages/index";
import Users from "./pages/users";
import AddUser from "./pages/add-user";
import UserDetail from "./pages/user-detail";
import "./App.css";

function App() {
  return (
    <Router>
      <div className="App">
        <Navigation />
        <main className="container">
          <Routes>
            <Route
              path="/"
              element={
                <Home />
              }
            />
            <Route
              path="/users"
              element={
                <Users />
              }
            />
            <Route
              path="/add-user"
              element={
                <AddUser />
              }
            />
            <Route
              path="/user/:id"
              element={
                <UserDetail />
              }
            />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;
