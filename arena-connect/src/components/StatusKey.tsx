/**
 * StatusKey Component
 * 
 * Legend/key for understanding the machine map visualization.
 * Explains the meaning of colors and shapes used in the map.
 * 
 * Shows:
 * - Available (green circle) - Machine is free to use
 * - Occupied (red circle) - Machine is currently in use
 * - PC (circle shape) - Gaming computer
 * - TV (rectangle shape) - Display/television
 */
const StatusKey = () => {
  return (
    <div className="bg-card border border-border rounded-lg p-6">
      <h3 className="text-xl font-semibold mb-4">Key</h3>
      
      <div className="space-y-3">
        {/* Available Status - Green */}
        <div className="flex items-center gap-3">
          <div 
            className="w-8 h-8 rounded-full bg-status-available border-2 border-status-available" 
            aria-hidden="true"
          />
          <span className="text-foreground">Available</span>
        </div>
        
        {/* Occupied Status - Red */}
        <div className="flex items-center gap-3">
          <div 
            className="w-8 h-8 rounded-full bg-status-occupied border-2 border-status-occupied" 
            aria-hidden="true"
          />
          <span className="text-foreground">Occupied</span>
        </div>
        
        {/* PC Shape Indicator */}
        <div className="flex items-center gap-3">
          <div 
            className="w-8 h-8 rounded-full bg-background border-2 border-border" 
            aria-hidden="true"
          />
          <span className="text-foreground">PC</span>
        </div>
        
        {/* TV Shape Indicator */}
        <div className="flex items-center gap-3">
          <div 
            className="w-12 h-4 bg-background border-2 border-border" 
            aria-hidden="true"
          />
          <span className="text-foreground">TV</span>
        </div>
      </div>
    </div>
  );
};

export default StatusKey;
