import "./globals.css";

export const metadata = {
  title: "Agent Voice",
  description: "Voice interface for the agent"
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="es">
      <body>
        <main>{children}</main>
      </body>
    </html>
  );
}
