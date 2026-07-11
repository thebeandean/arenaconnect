import { Moon, Sun } from "lucide-react";
import { Button } from "@/components/ui/button";
import { useState, useEffect } from "react";

/**
 * Navigation item interface for type safety.
 */
interface NavItem {
  sectionId: string;
  label: string;
}

/**
 * Header Component
 * 
 * Top navigation bar for single-page application with smooth scroll navigation.
 * Features include:
 * - Smooth scroll to page sections via anchor links
 * - Active section highlighting based on scroll position
 * - Light/dark mode toggle
 * - Sticky positioning with backdrop blur for modern aesthetic
 * - Responsive design for mobile and desktop
 * 
 * Uses UT Austin burnt orange for primary colors (active state).
 */
const Header = () => {
  const [darkMode, setDarkMode] = useState(false);
  const [activeSection, setActiveSection] = useState("machines");

  /**
   * Initialize dark mode state from document class on mount.
   * This ensures the toggle button reflects the current theme.
   */
  useEffect(() => {
    const isDark = document.documentElement.classList.contains('dark');
    setDarkMode(isDark);
  }, []);

  /**
   * Track active section based on scroll position.
   * Updates the active button as user scrolls through sections.
   */
  useEffect(() => {
    const handleScroll = () => {
      const sections = ['machines', 'calendar', 'reservations'];
      const scrollPosition = window.scrollY + 100; // Offset for header height

      for (const sectionId of sections) {
        const element = document.getElementById(sectionId);
        if (element) {
          const offsetTop = element.offsetTop;
          const offsetBottom = offsetTop + element.offsetHeight;
          
          if (scrollPosition >= offsetTop && scrollPosition < offsetBottom) {
            setActiveSection(sectionId);
            break;
          }
        }
      }
    };

    window.addEventListener('scroll', handleScroll);
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  /**
   * Toggle between light and dark mode.
   * Applies the 'dark' class to document root to trigger Tailwind dark mode variants.
   */
  const toggleDarkMode = () => {
    document.documentElement.classList.toggle('dark');
    setDarkMode(!darkMode);
    
    // Log theme change for analytics/debugging
    console.log(`Theme switched to: ${!darkMode ? 'dark' : 'light'} mode`);
  };

  /**
   * Smooth scroll to a section when navigation button is clicked.
   * Uses native smooth scrolling with offset for sticky header.
   */
  const scrollToSection = (sectionId: string) => {
    const element = document.getElementById(sectionId);
    if (element) {
      const offsetTop = element.offsetTop - 64; // Subtract header height (h-16 = 64px)
      window.scrollTo({
        top: offsetTop,
        behavior: 'smooth'
      });
      
      console.log(`Navigating to section: ${sectionId}`);
    }
  };

  // Navigation items configuration
  const navItems: NavItem[] = [
    { sectionId: "machines", label: "Available Machines" },
    { sectionId: "calendar", label: "Calendar" },
    { sectionId: "reservations", label: "Time & Reservations" },
  ];

  return (
    <header className="border-b border-border bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60 sticky top-0 z-50">
      <div className="container mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex h-16 items-center justify-between">
          {/* Primary Navigation */}
          <nav className="flex gap-2 sm:gap-3" role="navigation" aria-label="Main navigation">
            {navItems.map((item) => (
              <Button
                key={item.sectionId}
                variant={activeSection === item.sectionId ? "default" : "outline"}
                className="text-sm sm:text-base whitespace-nowrap"
                onClick={() => scrollToSection(item.sectionId)}
                aria-current={activeSection === item.sectionId ? "page" : undefined}
                aria-label={`Navigate to ${item.label} section`}
              >
                {item.label}
              </Button>
            ))}
          </nav>
          
          {/* Dark Mode Toggle */}
          <Button
            variant="ghost"
            size="icon"
            onClick={toggleDarkMode}
            className="ml-4"
            aria-label={`Switch to ${darkMode ? 'light' : 'dark'} mode`}
            title={`Switch to ${darkMode ? 'light' : 'dark'} mode`}
          >
            {darkMode ? (
              <Sun className="h-5 w-5" aria-hidden="true" />
            ) : (
              <Moon className="h-5 w-5" aria-hidden="true" />
            )}
          </Button>
        </div>
      </div>
    </header>
  );
};

export default Header;
