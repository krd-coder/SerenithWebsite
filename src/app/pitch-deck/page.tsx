import type { Metadata } from "next";
import { PitchDeckViewer } from "@/components/pitch-deck-viewer";

export const metadata: Metadata = {
  title: "Pitch Deck — Serenith",
  description:
    "Read the Serenith Pitch Deck in English or Polish in the PDF viewer.",
};

export default function PitchDeck() {
  return <PitchDeckViewer language="en" />;
}
