import type { Metadata } from "next";
import { PitchDeckViewer } from "@/components/pitch-deck-viewer";

export const metadata: Metadata = {
  title: "Pitch Deck PL — Serenith",
  description:
    "Przeczytaj Pitch Deck Serenith po polsku lub angielsku w przeglądarce PDF.",
};

export default function PolishPitchDeck() {
  return <PitchDeckViewer language="pl" />;
}
