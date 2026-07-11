import { cn } from "@/lib/utils";

/**
 * Machine interface representing a single PC or TV in the arena.
 * 
 * @property id - Unique identifier for the machine
 * @property type - Type of machine ('pc' or 'tv')
 * @property x - Horizontal position as percentage (0-100)
 * @property y - Vertical position as percentage (0-100)
 * @property hasGuest - Whether the machine is currently occupied
 */
interface Machine {
  id: string;
  type: 'pc' | 'tv';
  x: number;
  y: number;
  hasGuest: boolean;
}

interface MachineMapProps {
  title: string;
  machines: Machine[];
  className?: string;
}

/**
 * MachineMap Component
 * 
 * Displays a visual map of machines (PCs and TVs) in either the Lounge or Arena areas.
 * Each machine is rendered as an interactive element showing its availability status.
 * 
 * PCs are displayed as circles, TVs as rectangles.
 * Available machines are shown in green, occupied in red.
 * 
 * @param title - Area name (Lounge or Arena)
 * @param machines - Array of machine objects to display
 * @param className - Optional additional CSS classes
 */
const MachineMap = ({ title, machines, className }: MachineMapProps) => {
  /**
   * Render a PC machine as a circular element.
   * Shows availability status with color coding.
   */
  const renderPC = (machine: Machine) => (
    <div
      key={machine.id}
      className={cn(
        "absolute w-12 h-12 rounded-full border-2 cursor-pointer transition-all duration-300",
        "hover:scale-110 hover:shadow-lg flex items-center justify-center",
        "text-xs font-bold text-white",
        machine.hasGuest
          ? "bg-status-occupied border-status-occupied"
          : "bg-status-available border-status-available"
      )}
      style={{
        left: `${machine.x}%`,
        top: `${machine.y}%`,
        transform: 'translate(-50%, -50%)',
      }}
      title={`PC ${machine.id} - ${machine.hasGuest ? 'Occupied' : 'Available'}`}
    >
      {/* Display machine ID for identification */}
      <span className="opacity-90">{machine.id}</span>
    </div>
  );

  /**
   * Render a TV as a rectangular element.
   * TVs are not interactive and don't show guest status.
   */
  const renderTV = (machine: Machine) => (
    <div
      key={machine.id}
      className={cn(
        "absolute w-16 h-10 border-2 border-border bg-background",
        "flex items-center justify-center transition-all duration-300",
        "text-xs font-semibold text-muted-foreground"
      )}
      style={{
        left: `${machine.x}%`,
        top: `${machine.y}%`,
        transform: 'translate(-50%, -50%)',
      }}
      title={`TV ${machine.id}`}
    >
      {/* TV label */}
      <span>TV</span>
    </div>
  );

  return (
    <div className={cn("space-y-4", className)}>
      <h2 className="text-2xl font-semibold">{title}</h2>
      
      {/* Container for machine layout - uses relative positioning for absolute-positioned machines */}
      <div className="relative bg-card border border-border rounded-lg p-8 min-h-[500px]">
        {machines.map((machine) => 
          machine.type === 'tv' ? renderTV(machine) : renderPC(machine)
        )}
      </div>
      
      {/* Machine count display */}
      <p className="text-sm text-muted-foreground">
        {machines.filter(m => m.type === 'pc').length} PCs • {machines.filter(m => m.type === 'tv').length} TVs
      </p>
    </div>
  );
};

export default MachineMap;
