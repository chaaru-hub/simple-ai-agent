import ChatLayout from "./components/ChatLayout";
import AuthScreen from "./components/AuthScreen";
import { useAuth } from "./hooks/useAuth";
import { useTheme } from "./hooks/useTheme";

export default function App() {
  const { session, signIn, signOut } = useAuth();
  // Applies the stored theme on the login screen too
  useTheme();

  if (!session) {
    return <AuthScreen onAuthenticated={signIn} />;
  }
  return <ChatLayout session={session} onSignOut={signOut} />;
}
