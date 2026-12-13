type PitchDeckLanguage = "en" | "pl";

const documents = {
  en: {
    pdf: "/Serenith%20Pitch%20Deck%20EN.pdf",
    filename: "Serenith Pitch Deck EN.pdf",
    back: "← Back to Serenith",
    open: "Open PDF ↗",
    download: "Download PDF ↓",
    help: "If the PDF preview is unavailable in your browser, use Open PDF or Download PDF to read the document.",
  },
  pl: {
    pdf: "/Serenith%20Pitch%20Deck%20PL.pdf",
    filename: "Serenith Pitch Deck PL.pdf",
    back: "← Powrót do Serenith",
    open: "Otwórz PDF ↗",
    download: "Pobierz PDF ↓",
    help: "Jeśli podgląd PDF nie jest dostępny w Twojej przeglądarce, wybierz Otwórz PDF lub Pobierz PDF, aby przeczytać dokument.",
  },
} as const;

export function PitchDeckViewer({ language }: { language: PitchDeckLanguage }) {
  const document = documents[language];

  return (
    <main className="paper-page" lang={language}>
      <a className="back-link" href="/">
        {document.back}
      </a>
      <header className="paper-header">
        <div>
          <span className="eyebrow">SERENITH / PITCH DECK</span>
          <h1>Pitch Deck</h1>
        </div>
        <nav className="paper-languages" aria-label="Pitch Deck language">
          <a
            href="/pitch-deck/"
            hrefLang="en"
            lang="en"
            aria-label="English (EN)"
            aria-current={language === "en" ? "page" : undefined}
          >
            EN
          </a>
          <a
            href="/pitch-deck/pl/"
            hrefLang="pl"
            lang="pl"
            aria-label="Polski (PL)"
            aria-current={language === "pl" ? "page" : undefined}
          >
            PL
          </a>
        </nav>
        <div className="paper-actions">
          <a
            className="button button-secondary"
            href={document.pdf}
            target="_blank"
            rel="noopener noreferrer"
          >
            {document.open}
          </a>
          <a
            className="button button-primary"
            href={document.pdf}
            download={document.filename}
          >
            {document.download}
          </a>
        </div>
      </header>
      <iframe
        className="paper-viewer"
        src={`${document.pdf}#view=FitH`}
        title={`Serenith Pitch Deck ${language.toUpperCase()} PDF viewer`}
      />
      <p className="paper-viewer-help">{document.help}</p>
    </main>
  );
}
