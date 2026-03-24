import { CircleHelp } from "lucide-react";
import { DashboardCard, CardTitle } from "@/components/ui/cards";

type SuggestedQuestionsCardProps = {
  questions: string[];
};

export default function SuggestedQuestionsCard({ questions }: SuggestedQuestionsCardProps) {
  return (
    <DashboardCard>
      <div className="flex items-center gap-2">
        <CircleHelp className="h-4 w-4 text-cyan-300" />
        <CardTitle className="text-lg font-medium normal-case tracking-normal text-white/90">Suggested Questions</CardTitle>
      </div>

      {questions.length === 0 ? (
        <p className="mt-3 text-sm text-white/70">No follow-up investigation questions generated.</p>
      ) : (
        <ul className="mt-3 list-disc space-y-1 pl-5 text-sm text-white/75">
          {questions.map((question) => (
            <li key={question}>{question}</li>
          ))}
        </ul>
      )}
    </DashboardCard>
  );
}
