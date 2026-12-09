import { Car, Tractor, Drill, House, Flame, Bike, Monitor, Wrench, Package } from "lucide-react";

const CATEGORY_ICONS = [
  {
    keywords: ["vehicle", "car", "truck", "automotive", "suv"],
    icon: Car,
  },
  {
    keywords: ["tractor", "mower", "lawn", "garden", "outdoor"],
    icon: Tractor,
  },
  {
    keywords: ["power tool", "drill", "chainsaw", "saw"],
    icon: Drill,
  },
  {
    keywords: ["stove", "fireplace", "heating", "furnace"],
    icon: Flame,
  },
  {
    keywords: ["home", "house", "property", "building"],
    icon: House,
  },
  {
    keywords: ["bike", "bicycle", "motorcycle"],
    icon: Bike,
  },
  {
    keywords: ["computer", "electronic", "technology"],
    icon: Monitor,
  },
  {
    keywords: ["tool", "equipment", "machinery"],
    icon: Wrench,
  },
];

export default function AssetIcon({ category, size = 24 }) {
  const normalized = (category ?? "").toLowerCase();

  const match = CATEGORY_ICONS.find(({ keywords }) => keywords.some((keyword) => normalized.includes(keyword)));

  const Icon = match?.icon ?? Package;

  return <Icon size={size} strokeWidth={1.7} aria-hidden="true" />;
}
