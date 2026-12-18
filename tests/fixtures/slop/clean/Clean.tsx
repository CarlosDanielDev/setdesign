export const C = () => (
  <div className="grid grid-cols-3 gap-4">
    <Stat label="Users" />
    <Stat label="Orders" />
    <Stat label="Revenue" />
  </div>
);
export const T = () => <p className="text-xs text-muted">Updated today</p>;
export const S = () => <Spinner className="animate-spin" />;
