import { useState, useEffect } from "react";
import MachineMap from "@/components/MachineMap";
import StatusKey from "@/components/StatusKey";

/**
 * Machine type definition matching the MachineMap component.
 */
interface Machine {
  id: string;
  type: 'pc' | 'tv';
  x: number;
  y: number;
  hasGuest: boolean;
}

/**
 * Fixed layout for Lounge area machines based on the actual arena layout.
 * Coordinates are percentages of the container dimensions.
 */
const LOUNGE_LAYOUT: Omit<Machine, 'hasGuest'>[] = [
  // Top row - 4 PCs
  { id: '1', type: 'pc', x: 20, y: 20 },
  { id: '2', type: 'pc', x: 35, y: 20 },
  { id: '3', type: 'pc', x: 50, y: 20 },
  { id: '4', type: 'pc', x: 65, y: 20 },
  
  // Right side - 2 PCs
  { id: '5', type: 'pc', x: 85, y: 32 },
  { id: '6', type: 'pc', x: 85, y: 48 },
  
  // Bottom row - 4 PCs
  { id: '7', type: 'pc', x: 35, y: 70 },
  { id: '8', type: 'pc', x: 45, y: 70 },
  { id: '9', type: 'pc', x: 55, y: 70 },
  { id: '10', type: 'pc', x: 65, y: 70 },
  
  // TV on left wall
  { id: 'tv1', type: 'tv', x: 10, y: 40 },
];

/**
 * Fixed layout for Arena area machines based on the actual arena layout.
 * This represents the larger gaming area with multiple PC clusters and TVs.
 */
const ARENA_LAYOUT: Omit<Machine, 'hasGuest'>[] = [
  // Top row - 9 PCs
  { id: '11', type: 'pc', x: 10, y: 12 },
  { id: '12', type: 'pc', x: 20, y: 12 },
  { id: '13', type: 'pc', x: 30, y: 12 },
  { id: '14', type: 'pc', x: 40, y: 12 },
  { id: '15', type: 'pc', x: 50, y: 12 },
  { id: '16', type: 'pc', x: 60, y: 12 },
  { id: '17', type: 'pc', x: 70, y: 12 },
  { id: '18', type: 'pc', x: 80, y: 12 },
  { id: '19', type: 'pc', x: 90, y: 12 },
  
  // Left group - 4 PCs (2x2 grid)
  { id: '20', type: 'pc', x: 8, y: 28 },
  { id: '21', type: 'pc', x: 17, y: 28 },
  { id: '22', type: 'pc', x: 8, y: 38 },
  { id: '23', type: 'pc', x: 17, y: 38 },
  
  // Left-bottom - 2 PCs vertically aligned
  { id: '24', type: 'pc', x: 8, y: 53 },
  { id: '25', type: 'pc', x: 8, y: 63 },
  
  // Center-left vertical cluster - 6 PCs
  { id: '26', type: 'pc', x: 20, y: 48 },
  { id: '27', type: 'pc', x: 20, y: 55 },
  { id: '28', type: 'pc', x: 20, y: 62 },
  { id: '29', type: 'pc', x: 20, y: 69 },
  { id: '30', type: 'pc', x: 20, y: 76 },
  { id: '31', type: 'pc', x: 20, y: 83 },
  
  // Center top - 12 PCs (2 rows of 6)
  { id: '32', type: 'pc', x: 35, y: 33 },
  { id: '33', type: 'pc', x: 42, y: 33 },
  { id: '34', type: 'pc', x: 49, y: 33 },
  { id: '35', type: 'pc', x: 56, y: 33 },
  { id: '36', type: 'pc', x: 63, y: 33 },
  { id: '37', type: 'pc', x: 70, y: 33 },
  
  { id: '38', type: 'pc', x: 35, y: 43 },
  { id: '39', type: 'pc', x: 42, y: 43 },
  { id: '40', type: 'pc', x: 49, y: 43 },
  { id: '41', type: 'pc', x: 56, y: 43 },
  { id: '42', type: 'pc', x: 63, y: 43 },
  { id: '43', type: 'pc', x: 70, y: 43 },
  
  // Right cluster - 5 PCs
  { id: '44', type: 'pc', x: 75, y: 58 },
  { id: '45', type: 'pc', x: 84, y: 58 },
  { id: '46', type: 'pc', x: 84, y: 68 },
  { id: '47', type: 'pc', x: 91, y: 68 },
  { id: '48', type: 'pc', x: 91, y: 78 },
  
  // TVs and displays
  { id: 'tv2', type: 'tv', x: 32, y: 80 },
  { id: 'tv3', type: 'tv', x: 42, y: 91 },
  { id: 'tv4', type: 'tv', x: 52, y: 91 },
  { id: 'tv5', type: 'tv', x: 62, y: 91 },
];

/**
 * Initialize with default "no guest" status for machines.
 * This provides fallback data while the API loads.
 */
const getDefaultMachines = (layout: Omit<Machine, 'hasGuest'>[]): Machine[] => {
  return layout.map(machine => ({
    ...machine,
    hasGuest: false,
  }));
};

/**
 * AvailableMachines Page Component
 * 
 * Displays the current availability status of all machines in the arena.
 * Updates every 5 minutes during operating hours (12 PM - 11 PM).
 * 
 * Features:
 * - Real-time machine status from ggLeap API
 * - Separate views for Lounge and Arena areas
 * - Visual status key for easy reference
 * - Automatic polling during business hours
 */
const AvailableMachines = () => {
  // State for machine availability - initialized with default (no guests)
  const [loungeMachines, setLoungeMachines] = useState<Machine[]>(getDefaultMachines(LOUNGE_LAYOUT));
  const [arenaMachines, setArenaMachines] = useState<Machine[]>(getDefaultMachines(ARENA_LAYOUT));
  const [isLoading, setIsLoading] = useState(false);
  const [lastUpdate, setLastUpdate] = useState<Date | null>(null);

  useEffect(() => {
    /**
     * Fetch updated machine status from backend API.
     * Calls the real ggLeap API via our backend.
     */
    const fetchMachineStatus = async () => {
      const now = new Date();
      const hour = now.getHours();
      
      // Only update during arena operating hours (12 PM - 11 PM)
      if (hour >= 12 && hour < 23) {
        console.log('Fetching machine status from backend at', now.toLocaleTimeString());
        setIsLoading(true);
        
        try {
          // Fetch lounge machines
          const loungeResponse = await fetch('http://localhost:5000/api/machines/lounge');
          if (loungeResponse.ok) {
            const loungeData = await loungeResponse.json();
            setLoungeMachines(loungeData);
            console.log(`Updated ${loungeData.length} lounge machines`);
          } else {
            console.error('Failed to fetch lounge machines:', loungeResponse.status);
          }
          
          // Fetch arena machines
          const arenaResponse = await fetch('http://localhost:5000/api/machines/arena');
          if (arenaResponse.ok) {
            const arenaData = await arenaResponse.json();
            setArenaMachines(arenaData);
            console.log(`Updated ${arenaData.length} arena machines`);
          } else {
            console.error('Failed to fetch arena machines:', arenaResponse.status);
          }
          
          setLastUpdate(now);
          console.log('Machine status update successful');
          
        } catch (error) {
          console.error('Error fetching machine status:', error);
        } finally {
          setIsLoading(false);
        }
      } else {
        console.log('Outside operating hours (12 PM - 11 PM) - skipping update');
      }
    };

    // Fetch immediately on mount
    fetchMachineStatus();

    // Set up polling interval - every 5 minutes
    const interval = setInterval(fetchMachineStatus, 5 * 60 * 1000);

    // Cleanup interval on component unmount
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="container mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div className="flex justify-between items-center mb-8">
        <h1 className="text-4xl font-bold">Available Machines</h1>
        
        {/* Status indicator */}
        <div className="text-sm text-muted-foreground">
          {isLoading ? (
            <span className="flex items-center gap-2">
              <span className="inline-block w-2 h-2 bg-primary rounded-full animate-pulse"></span>
              Updating...
            </span>
          ) : lastUpdate ? (
            <span>
              Last updated: {lastUpdate.toLocaleTimeString()}
            </span>
          ) : (
            <span>Loading...</span>
          )}
        </div>
      </div>
      
      <div className="grid lg:grid-cols-[1fr,300px] gap-8">
        <div className="space-y-8">
          <MachineMap title="Lounge" machines={loungeMachines} />
          <MachineMap title="Arena" machines={arenaMachines} />
        </div>
        
        <div className="lg:sticky lg:top-24 h-fit">
          <StatusKey />
        </div>
      </div>
    </div>
  );
};

export default AvailableMachines;
