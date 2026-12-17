import format from '@commitlint/format';
import type { Formatter } from '@commitlint/types';

const messages: Record<string, string> = {
    'type-enum':
        'type must be one of: build, chore, ci, docs, feat, fix, init, perf, refactor, revert, style, test',
    'type-empty': 'start the commit with a type, e.g. feat: add login',
    'subject-empty':
        'add a description: start with a type (e.g. feat: add login) or use the merged-commit format <JIRA ticket title> [COSMIC-NNN] (#PR)',
    'subject-case': 'keep the description lowercase, e.g. feat: add login',
    'subject-full-stop': 'do not end the description with a period',
    'scope-case': 'keep the scope lowercase',
    'body-leading-blank': 'leave a blank line before the commit body',
    'footer-leading-blank': 'leave a blank line before commit footers',
};

const formatter: Formatter = (report, options) => {
    for (const result of report.results ?? []) {
        for (const problem of [...(result.errors ?? []), ...(result.warnings ?? [])]) {
            problem.message = messages[problem.name] ?? problem.message;
        }
    }
    const output = format(report, options);
    const hasProblems = (report.results ?? []).some(
        (result) => (result.errors?.length ?? 0) + (result.warnings?.length ?? 0) > 0,
    );
    return hasProblems
        ? `${output}\nSee docs/conventions/GIT.md for the full commit message convention.`
        : output;
};

export default formatter;