import { Toaster } from "@/components/ui/toaster";
import { Toaster as Sonner } from "@/components/ui/sonner";
import { TooltipProvider } from "@/components/ui/tooltip";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import Header from "./components/Header";
import Footer from "./components/Footer";
import Home from "./pages/Home";

const queryClient = new QueryClient();

/**
 * Main Application Component
 * 
 * Single-page application architecture with smooth scroll navigation.
 * 
 * Benefits:
 * - No routing means no component remounting
 * - Machine status polling persists across navigation
 * - Reduced API calls and better performance
 * - Smooth user experience with continuous scrolling
 * 
 * The Home page contains all three sections:
 * - Available Machines (with real-time polling)
 * - Calendar (embedded Google Calendar)
 * - Time & Reservations (user lookup and external links)
 */
const App = () => (
  <QueryClientProvider client={queryClient}>
    <TooltipProvider>
      <Toaster />
      <Sonner />
      <div className="flex flex-col min-h-screen">
        <Header />
        <main className="flex-1">
          <Home />
        </main>
        <Footer />
      </div>
    </TooltipProvider>
  </QueryClientProvider>
);

export default App;
