# Menu & Session Configuration

## Overview

The main menu allows the user to configure a training session before starting. All interaction is touch-based on a 7" screen, so controls must be large and easy to hit.

## Parameters

### Mode

- **Count** — Tally touches on each sensor. Every touch counts.
- **Reaction** — Screen flashes a color; player hits the matching sensor. Records response time and hit/miss.

### Session End Conditions

The session ends when the **first** of these conditions is met. Each can be enabled or disabled independently. At least one must be enabled.

#### Duration

Wall-clock time for the session.

- Options: 30s, 1m, 2m, 5m, 10m, No limit
- Default: No limit

#### Touches

Number of successful touches to end the session.

- In **count mode**: every sensor hit counts as a touch.
- In **reaction mode**: only correct hits count (misses and timeouts do not).
- Options: 10, 20, 50, 100, No limit
- Default: No limit

#### Rounds

Number of rounds to end the session.

- In **count mode**: equivalent to touches (every hit is a round), so this parameter is hidden when count mode is selected.
- In **reaction mode**: each prompt (hit, miss, or timeout) is one round.
- Options: 10, 20, 50, 100, No limit
- Default: No limit

### Reaction Mode Parameters

These are only shown when reaction mode is selected.

#### Time Limit

Time the player has to touch the correct sensor after the prompt appears. Exceeding this records a miss.

- Options: 0.5s, 0.75s, 1s, 1.5s, 2s, No limit
- Default: 1s

#### Reset Time

Random delay between the end of one round and the start of the next prompt. Prevents the player from falling into a rhythm.

- Displayed as a range (min–max).
- Options for min: 1s, 2s, 3s
- Options for max: 3s, 4s, 5s, 7s
- Constraint: max must be > min. The UI should enforce this (e.g. adjusting the other value if needed).
- Default: 3–5s

### Start Delay

Countdown before the first round begins. Gives the player time to get into position.

- Options: 3s, 5s, 10s, None
- Default: 5s

#### Countdown Behavior

The last 3 seconds always have an audible buzzer countdown:

1. **3, 2, 1** — short beep on each, large number displayed on screen.
2. **GO** — long beep (~0.5s), screen transitions to the first round.

If the start delay is longer than 3s (e.g. 5s), the first portion is silent with just the number on screen, and the beeps kick in for the final 3 seconds.

If start delay is None, skip straight to the first round with no countdown.

## UI Layout

The menu is a single scrollable or paged screen. Each parameter is a row with:

- **Label** on the left (e.g. "Duration")
- **Current value** displayed prominently
- **Left/right arrows** (or tap-to-cycle) to change the value

At the bottom:

- **Start** button (large, prominent)
- **X** button in top-right corner to quit (existing)

When the user changes **Mode**, reaction-only parameters (time limit, reset time, rounds) appear or disappear.

## Session End Behavior

When a session ends (any end condition met):

- Buzzer sounds a distinct pattern (e.g. two short beeps) to signal completion.
- Screen shows a summary: total touches, accuracy (reaction mode), average response time (reaction mode), session duration.
- A **Done** button returns to the main menu.

## Future Considerations

- Persist last-used settings so the user doesn't have to reconfigure each time.
- Custom numeric entry for advanced users (e.g. type in an exact duration).
- Per-sensor statistics on the summary screen (left vs right accuracy/speed).
