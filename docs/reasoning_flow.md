# Reasoning Flow

## Input to Facts

Text and uploaded files are parsed into candidate sentences. Each sentence is converted to one or more facts with:

- subject
- attribute
- value
- polarity/negation
- time context

## Contradiction Resolution

Facts are compared by subject and normalized attribute. Contradictions are detected by:

- semantic opposites
- negation mismatch
- numeric mismatch
- location and timeline mismatch
- hardcoded conflict rules for critical demo cases

## Decision Stage

Statements are scored with weighted penalties and support boosts. Highest confidence statement with the least contradiction load is selected as most likely truth.

## Outputs

- verdict
- reliability score
- grouped conflicts
- contradiction graph
- suggested questions
- truth report
