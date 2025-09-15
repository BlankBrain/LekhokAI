import { SignIn } from '@clerk/nextjs';

export default function SignInPage() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 flex items-center justify-center p-4">
      <SignIn 
        appearance={{
          elements: {
            rootBox: "mx-auto",
            card: "bg-white/10 backdrop-blur-xl shadow-2xl border border-white/20",
            headerTitle: "text-white font-bold",
            headerSubtitle: "text-white/80",
            socialButtonsBlockButton: "bg-white/10 border-white/20 text-white hover:bg-white/20",
            formFieldLabel: "text-white/90",
            formFieldInput: "bg-white/10 border-white/20 text-white placeholder:text-white/50",
            formButtonPrimary: "bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700",
            footerActionLink: "text-purple-400 hover:text-purple-300",
            identityPreviewText: "text-white/90",
            identityPreviewEditButtonIcon: "text-purple-400",
          },
          variables: {
            colorPrimary: "#8B5CF6",
            colorBackground: "transparent",
            colorInputBackground: "rgba(255, 255, 255, 0.1)",
            colorInputText: "#ffffff",
          }
        }}
      />
    </div>
  );
}