export const formatMoney = (value?: number | null) =>
  new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR" }).format(value || 0);

export const barClass = (percent: number) =>
  percent > 100 ? "bg-surface-red-7" : percent >= 80 ? "bg-surface-amber-7" : "bg-surface-green-7";

export const totalsBy = (rows: Record<string, any>[], key: string) => {
  const totals: Record<string, number> = {};
  for (const row of rows) totals[row[key]] = (totals[row[key]] || 0) + row.total;
  return Object.entries(totals)
    .map(([label, total]) => ({ label, total }))
    .sort((a, b) => b.total - a.total);
};
