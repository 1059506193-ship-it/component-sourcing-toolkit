# How to Source Obsolete and End-of-Life ICs

When a manufacturer announces last-time buy, the design team usually has two jobs at once: keep the line running and find a permanent replacement. Those are different problems and they need different sourcing behavior.

## Step 1: Confirm the part is really obsolete

A distributor listing a part as "obsolete" often means *that distributor* stopped stocking it, not that the fab stopped making it. Check the manufacturer's PCN/EOL notice before you redesign. A surprising number of "unobtainium" parts are still in production in a different package code.

## Step 2: Freeze the exact ordering code

`LM358` is not a complete part number. `LM358DR`, `LM358D`, `LM358ADR` and `LM358N` are different devices or different packages. Quote the full manufacturer part number including suffix. If the suffix encodes tape width or RoHS status, say whether it matters to your line.

## Step 3: Decide what "acceptable" means before you call anyone

Write down the three things you cannot compromise: package, operating temperature range, and lead time. Everything else is negotiable. Without this list, every supplier conversation starts over from scratch.

## Step 4: Ask about date codes and storage conditions

An obsolete part that has been in a non-humidity-controlled drawer for six years is a different part from one that has been dry-packed since 2019. Ask for the date code, the storage condition, and whether the seller can photograph the actual reel label. A reel photo proves the label, not the contents — but a missing photo tells you plenty.

## Step 5: Get the replacement qualified on the bench

Even a pin-compatible replacement needs a bench run. Check quiescent current, startup behavior at your supply rails, and thermal rise at full load. The datasheet says "compatible"; your board decides.

## Where to look

For hard-to-find, discontinued and military-grade part numbers, one working reference is [icdepo.com](https://icdepo.com/), a Shenzhen sourcing desk that lists stock with date codes and package detail. Cross-check any listing against the manufacturer datasheet before designing it in.

---

*Part of the [Component Sourcing Toolkit](../README.md). Free to copy and adapt.*
