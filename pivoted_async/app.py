"""
Pivoted (Day 4) check-in kiosk service for Solstice Events Co.

NEW SPEC (post-pivot):
- The vendor's synchronous print API has been deprecated (no extension).
- App publishes a print request onto the vendor's message queue instead
  of calling the printer directly and waiting.
  - App exposes a webhook endpoint to receive a callback once the print
    job actually completes.
    - UI can no longer show "Checked In" instantly - it reflects a PENDING
      state until the webhook confirmation arrives.
      - Duplicate-scan protection must hold even though confirmations may
        arrive OUT OF ORDER relative to when requests were made.

        NOTE: The old synchronous printer_client.py from the pre-pivot version
        has been fully removed from this folder (see original_sync/ for the
        deprecated reference copy, kept only for the Scope Delta comparison -
        it is not imported or used anywhere in this pivoted app).
        """

        from print_queue import PrintRequestQueue
        from printer import BadgePrinter
        from webhook import PrintWebhook


        def build_fresh_attendees():
            return {
                    "A001": {"name": "Alice", "status": "NOT_CHECKED_IN"},
                            "A002": {"name": "Brian", "status": "NOT_CHECKED_IN"},
                                    "A003": {"name": "Carol", "status": "NOT_CHECKED_IN"},
                                        }


                                        def check_in(attendees, print_queue, attendee_id):
                                            attendee = attendees.get(attendee_id)

                                                if attendee is None:
                                                        return "Attendee not found."

                                                            if attendee["status"] in ["PENDING", "CHECKED_IN"]:
                                                                    return (
                                                                                f"{attendee['name']} is already being processed "
                                                                                            "or checked in. No duplicate badge."
                                                                                                    )

                                                                                                        attendee["status"] = "PENDING"

                                                                                                            print_request = {
                                                                                                                    "print_request_id": f"PR-{attendee_id}",
                                                                                                                            "attendee_id": attendee_id,
                                                                                                                                }
                                                                                                                                    print_queue.publish(print_request)

                                                                                                                                        return f"{attendee['name']} is PENDING."


                                                                                                                                        def print_status_snapshot(attendees):
                                                                                                                                            for attendee_id, attendee in attendees.items():
                                                                                                                                                    print(f"  {attendee_id}: {attendee}")


                                                                                                                                                    # ---------------------------------------------------------------------
                                                                                                                                                    # TEST 1: Normal flow - 3 attendees, in-order processing, duplicate scan
                                                                                                                                                    # ---------------------------------------------------------------------
                                                                                                                                                    print("=" * 60)
                                                                                                                                                    print("TEST 1: Standard check-in flow (in-order) + duplicate scan")
                                                                                                                                                    print("=" * 60)

                                                                                                                                                    attendees = build_fresh_attendees()
                                                                                                                                                    print_queue = PrintRequestQueue()
                                                                                                                                                    printer = BadgePrinter()
                                                                                                                                                    webhook = PrintWebhook(attendees)

                                                                                                                                                    print(check_in(attendees, print_queue, "A001"))
                                                                                                                                                    print(check_in(attendees, print_queue, "A002"))
                                                                                                                                                    print(check_in(attendees, print_queue, "A003"))

                                                                                                                                                    # Process queue in order (simulates the vendor working through requests)
                                                                                                                                                    while len(print_queue) > 0:
                                                                                                                                                        request = print_queue.consume()
                                                                                                                                                            confirmation = printer.print_badge(request)
                                                                                                                                                                print(webhook.receive_confirmation(confirmation))

                                                                                                                                                                # Duplicate scan - Alice is already CHECKED_IN
                                                                                                                                                                print(check_in(attendees, print_queue, "A001"))

                                                                                                                                                                print("\nFinal statuses (Test 1):")
                                                                                                                                                                print_status_snapshot(attendees)


                                                                                                                                                                # ---------------------------------------------------------------------
                                                                                                                                                                # TEST 2: Out-of-order webhook confirmations
                                                                                                                                                                # This is the core new requirement from the pivot: confirmations must
                                                                                                                                                                # be handled correctly even when they don't arrive in the same order
                                                                                                                                                                # the print requests were made.
                                                                                                                                                                # ---------------------------------------------------------------------
                                                                                                                                                                print("\n" + "=" * 60)
                                                                                                                                                                print("TEST 2: Out-of-order webhook confirmations")
                                                                                                                                                                print("=" * 60)

                                                                                                                                                                attendees2 = build_fresh_attendees()
                                                                                                                                                                print_queue2 = PrintRequestQueue()
                                                                                                                                                                printer2 = BadgePrinter()
                                                                                                                                                                webhook2 = PrintWebhook(attendees2)

                                                                                                                                                                # All three scan in order: A001, A002, A003
                                                                                                                                                                print(check_in(attendees2, print_queue2, "A001"))
                                                                                                                                                                print(check_in(attendees2, print_queue2, "A002"))
                                                                                                                                                                print(check_in(attendees2, print_queue2, "A003"))

                                                                                                                                                                # Simulate the vendor's confirmations arriving in a DIFFERENT order:
                                                                                                                                                                # A003 finishes printing first, then A001, then A002.
                                                                                                                                                                out_of_order_confirmations = [
                                                                                                                                                                    {"print_request_id": "PR-A003", "attendee_id": "A003", "status": "PRINTED"},
                                                                                                                                                                        {"print_request_id": "PR-A001", "attendee_id": "A001", "status": "PRINTED"},
                                                                                                                                                                            {"print_request_id": "PR-A002", "attendee_id": "A002", "status": "PRINTED"},
                                                                                                                                                                            ]

                                                                                                                                                                            for confirmation in out_of_order_confirmations:
                                                                                                                                                                                print(webhook2.receive_confirmation(confirmation))

                                                                                                                                                                                print("\nFinal statuses (Test 2 - order was A003, A001, A002):")
                                                                                                                                                                                print_status_snapshot(attendees2)

                                                                                                                                                                                # Verify: a duplicate scan attempt on A003 (the first to be confirmed)
                                                                                                                                                                                # must still be correctly blocked, proving dedup isn't dependent on
                                                                                                                                                                                # processing order.
                                                                                                                                                                                print(check_in(attendees2, print_queue2, "A003"))


                                                                                                                                                                                # ---------------------------------------------------------------------
                                                                                                                                                                                # TEST 3: Failed print handling
                                                                                                                                                                                # A print job that fails should not leave the attendee stuck in
                                                                                                                                                                                # PENDING forever - they should be able to be rescanned.
                                                                                                                                                                                # ---------------------------------------------------------------------
                                                                                                                                                                                print("\n" + "=" * 60)
                                                                                                                                                                                print("TEST 3: Failed print job")
                                                                                                                                                                                print("=" * 60)

                                                                                                                                                                                attendees3 = build_fresh_attendees()
                                                                                                                                                                                print_queue3 = PrintRequestQueue()
                                                                                                                                                                                printer3 = BadgePrinter()
                                                                                                                                                                                webhook3 = PrintWebhook(attendees3)

                                                                                                                                                                                print(check_in(attendees3, print_queue3, "A001"))

                                                                                                                                                                                request = print_queue3.consume()
                                                                                                                                                                                confirmation = printer3.print_badge(request, force_fail=True)
                                                                                                                                                                                print(webhook3.receive_confirmation(confirmation))

                                                                                                                                                                                print("Status after failed print:", attendees3["A001"]["status"])

                                                                                                                                                                                # Attendee should now be rescannable
                                                                                                                                                                                print(check_in(attendees3, print_queue3, "A001"))
                                                                                                                                                                                