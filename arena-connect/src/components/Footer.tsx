/**
 * Footer Component
 * 
 * Page footer displayed at the bottom of all pages.
 * Shows copyright information and branding.
 * 
 * Uses minimal design to stay out of the way while providing
 * necessary legal information.
 */
const Footer = () => {
  // Get current year dynamically for copyright notice
  const currentYear = new Date().getFullYear();

  return (
    <footer className="border-t border-border bg-background mt-auto">
      <div className="container mx-auto px-4 sm:px-6 lg:px-8 py-6">
        <div className="text-center text-sm text-muted-foreground">
          {/* Copyright notice with dynamic year */}
          <p>© {currentYear} Longhorn Gaming. All rights reserved.</p>
          
          {/* Additional footer links can be added here */}
          {/* Example: Privacy Policy, Terms of Service, Contact */}
        </div>
      </div>
    </footer>
  );
};

export default Footer;
