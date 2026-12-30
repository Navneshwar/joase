def parcel_handoff_desk(handoffs):
    senders = {sender for sender, receiver in handoffs}
    for sender, receiver in handoffs:
        if receiver not in senders:
            return receiver
