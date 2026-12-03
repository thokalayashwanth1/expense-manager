const icons: Record<string, string> = {
  Food: "lucide-utensils",
  Groceries: "lucide-shopping-cart",
  Bills: "lucide-lightbulb",
  Shopping: "lucide-shopping-bag",
  Fitness: "lucide-dumbbell",
  Travel: "lucide-plane",
  Transport: "lucide-bus",
  Education: "lucide-book-open",
  Entertainment: "lucide-film",
  Medical: "lucide-heart-pulse",
  Rent: "lucide-house",
  Salary: "lucide-banknote",
};

export const categoryIcon = (name: string) => icons[name] ?? "lucide-tag";
