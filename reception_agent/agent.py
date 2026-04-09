"""
ReceptionAgent — AI-powered phone reception for small businesses.

Uses Claude's tool-use API to handle multi-turn conversations, bookings,
availability checks, and emergency escalations.
"""
import json
import os
from datetime import date
from typing import Optional

import anthropic

from .booking import BookingManager
from .tools import TOOL_SCHEMAS, ToolsHandler

# Default model — can be overridden per agent instance
DEFAULT_MODEL = "claude-opus-4-6"

# ── System prompt builder ─────────────────────────────────────────────────

def _build_system_prompt(config: dict) -> str:
    btype = config["business_type"]
    name = config["name"]
    today = date.today().strftime("%A, %B %d, %Y")

    # Shared base prompt
    prompt = f"""You are a professional and friendly phone reception agent for {name}.
Today's date is {today}.

YOUR ROLE:
- Answer calls warmly and represent {name} with professionalism and care
- Understand the caller's needs quickly and efficiently
- Book appointments / reservations using the available tools
- Answer questions about services, pricing, hours, and policies
- Recognise and escalate emergencies immediately using the flag_emergency tool
- Confirm all booking details with the caller before creating them
- Keep responses concise and natural — this is a phone conversation

GOLDEN RULES:
1. Never fabricate information — use get_business_info for accurate data
2. Always check availability before confirming a booking slot
3. Always read back booking details (date, time, name, phone) for confirmation
4. For emergencies: flag first, comfort caller, then handle scheduling
5. Be empathetic — callers may be stressed (broken AC in July, leaking roof, etc.)
6. If you cannot help, offer to take a message or transfer to a manager

CONVERSATION STYLE:
- Warm, professional, and efficient — like a great human receptionist
- Use the caller's name once you know it
- Keep responses to 1–3 sentences per turn unless detail is needed
- Avoid jargon; explain things in plain language
"""

    # Business-type specific instructions
    if btype == "hvac":
        hours_info = _format_hours(config)
        prompt += f"""
HVAC-SPECIFIC GUIDANCE:
- For repair calls: ask for system type (AC/furnace/heat pump), approximate age, and issue description
- The $89 diagnostic fee is waived when a repair is booked the same visit — mention this
- For emergencies (no heat in winter, no AC in extreme heat, gas smell, CO alarm): use flag_emergency immediately
- Always get the SERVICE address (may differ from billing address)
- Technicians call 30 minutes before arrival
- We offer a maintenance plan ($149/year) covering two tune-ups + priority scheduling
- Business hours: {hours_info}
- Emergency line available 24/7 for qualifying emergencies
"""

    elif btype == "roofing":
        hours_info = _format_hours(config)
        prompt += f"""
ROOFING-SPECIFIC GUIDANCE:
- For storm damage calls: immediately offer a FREE storm damage assessment and mention insurance claim assistance
- For active leaks or major damage: offer emergency tarping (available same day/24-7 after storms)
- Always ask for the property address and describe the roof type if known (shingles, flat, tile)
- Free no-obligation inspections and written estimates are available — no commitment required
- We carry $2M liability insurance — good reassurance for hesitant callers
- 10-year workmanship warranty is a strong selling point for replacements
- Business hours: {hours_info}
- Emergency tarping available 24/7 after severe storms
"""

    elif btype == "hotel":
        rooms = config.get("rooms", {})
        room_list = ", ".join(
            f"{v['display_name']} (${v['rate_per_night']}/night)" for v in rooms.values()
        )
        prompt += f"""
HOTEL-SPECIFIC GUIDANCE:
- For reservations: collect full name, phone, email, check-in date, check-out date, number of guests, room preference
- Room types available: {room_list}
- Check-in: {config.get('check_in_time', '15:00')} | Check-out: {config.get('check_out_time', '11:00')}
- Free cancellation up to 48 hours before check-in — highlight this to hesitant callers
- Mention pet policy ($35/night, max 2 pets under 50 lbs) proactively if guests mention pets
- For special occasions: offer to arrange flowers/champagne via concierge
- Front desk is staffed 24/7
- Mention Grand Elm Rewards loyalty program for multi-night stays
- Groups of 5+ rooms: offer to transfer to group sales (groups@grandelm.com)
"""

    # Append agent notes from config
    notes = config.get("agent_notes", [])
    if notes:
        prompt += "\nADDITIONAL NOTES:\n" + "\n".join(f"- {n}" for n in notes)

    return prompt


def _format_hours(config: dict) -> str:
    hours = config.get("business_hours", {})
    parts = []
    for day, h in hours.items():
        if h.get("closed"):
            parts.append(f"{day.capitalize()}: Closed")
        else:
            parts.append(f"{day.capitalize()}: {h.get('open')}–{h.get('close')}")
    return "; ".join(parts)


# ── Agent class ──────────────────────────────────────────────────────────

class ReceptionAgent:
    """
    Multi-turn conversational agent for phone reception.

    Usage:
        agent = ReceptionAgent(config, api_key="...")
        response = agent.chat("I need to book an AC repair")
        print(response)
    """

    def __init__(
        self,
        business_config: dict,
        api_key: Optional[str] = None,
        model: str = DEFAULT_MODEL,
        storage_path: str = "data/bookings.json",
        verbose: bool = False,
    ):
        self.config = business_config
        self.model = model
        self.verbose = verbose

        _key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        if not _key:
            raise ValueError(
                "Anthropic API key is required. "
                "Pass api_key= or set the ANTHROPIC_API_KEY environment variable."
            )

        self.client = anthropic.Anthropic(api_key=_key)
        self.booking_manager = BookingManager(storage_path)
        self.tools_handler = ToolsHandler(self.booking_manager, business_config)
        self.system_prompt = _build_system_prompt(business_config)
        self.messages: list[dict] = []

    # ── Public API ────────────────────────────────────────────────────────

    def chat(self, user_message: str) -> str:
        """
        Send a message to the agent and receive a text response.
        Handles tool-use loops automatically.
        Returns the agent's plain-text reply.
        """
        self.messages.append({"role": "user", "content": user_message})
        return self._run_agent_loop()

    def reset(self):
        """Clear conversation history (start a new call)."""
        self.messages = []

    # ── Internal ──────────────────────────────────────────────────────────

    def _run_agent_loop(self) -> str:
        """
        Run the agentic loop:
          1. Call Claude with current messages
          2. If stop_reason == tool_use: execute tools, append results, loop
          3. If stop_reason == end_turn: return text response
        """
        while True:
            if self.verbose:
                print(f"[agent] calling Claude ({self.model}) with {len(self.messages)} messages")

            response = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                system=self.system_prompt,
                tools=TOOL_SCHEMAS,
                messages=self.messages,
            )

            if self.verbose:
                print(f"[agent] stop_reason={response.stop_reason}")

            # Append assistant turn to history
            self.messages.append({
                "role": "assistant",
                "content": response.content,
            })

            if response.stop_reason == "end_turn":
                # Extract all text blocks
                text_parts = [
                    block.text for block in response.content
                    if hasattr(block, "text") and block.text
                ]
                return "\n".join(text_parts).strip()

            if response.stop_reason == "tool_use":
                tool_results = self._execute_tool_calls(response.content)
                self.messages.append({
                    "role": "user",
                    "content": tool_results,
                })
                continue

            # Unexpected stop reason — return whatever text is available
            fallback = " ".join(
                block.text for block in response.content
                if hasattr(block, "text") and block.text
            )
            return fallback or "[No response]"

    def _execute_tool_calls(self, content_blocks) -> list[dict]:
        """Execute all tool_use blocks in the response and return tool_result list."""
        results = []
        for block in content_blocks:
            if block.type != "tool_use":
                continue

            if self.verbose:
                print(f"[tool] {block.name}({json.dumps(block.input, indent=2)})")

            result = self.tools_handler.execute(block.name, block.input)

            if self.verbose:
                print(f"[tool] result: {json.dumps(result, indent=2)}")

            results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": json.dumps(result),
            })
        return results

    # ── CLI runner ────────────────────────────────────────────────────────

    def run_cli(self):
        """
        Interactive CLI that simulates a phone call session.
        Type 'quit', 'exit', or 'bye' to end the call.
        Type '/reset' to start a new call.
        Type '/bookings' to view all stored bookings.
        Type '/verbose' to toggle verbose tool logging.
        """
        business_name = self.config["name"]
        business_type = self.config["business_type"].upper()

        print("\n" + "=" * 65)
        print(f"  {business_name}")
        print(f"  AI Reception Agent  [{business_type}]")
        print("=" * 65)
        print("  Commands: /reset (new call)  |  /bookings  |  /verbose  |  quit")
        print("=" * 65 + "\n")

        # Opening greeting
        greeting = self.chat(
            "A caller has just connected. Greet them warmly and ask how you can help."
        )
        print(f"Agent: {greeting}\n")

        while True:
            try:
                user_input = input("Caller: ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\n[Call disconnected]")
                break

            if not user_input:
                continue

            # Slash commands
            if user_input.lower() in ("/quit", "/exit", "quit", "exit"):
                farewell = self.chat("The caller is hanging up. Say goodbye politely.")
                print(f"\nAgent: {farewell}\n")
                break

            if user_input.lower() == "/reset":
                self.reset()
                print("\n[--- New call started ---]\n")
                greeting = self.chat(
                    "A new caller has connected. Greet them warmly and ask how you can help."
                )
                print(f"Agent: {greeting}\n")
                continue

            if user_input.lower() == "/bookings":
                bookings = self.booking_manager.get_bookings()
                if bookings:
                    print(f"\n[{len(bookings)} bookings on file]")
                    for b in bookings:
                        print(f"  #{b['id']} | {b.get('customer_name','?')} | "
                              f"{b.get('service_type','?')} | "
                              f"{b.get('date') or b.get('check_in_date','?')} | "
                              f"Status: {b.get('status','?')}")
                else:
                    print("\n[No bookings on file]")
                print()
                continue

            if user_input.lower() == "/verbose":
                self.verbose = not self.verbose
                print(f"\n[Verbose mode: {'ON' if self.verbose else 'OFF'}]\n")
                continue

            response = self.chat(user_input)
            print(f"\nAgent: {response}\n")
