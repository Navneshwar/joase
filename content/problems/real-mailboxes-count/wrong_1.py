def real_mailboxes_count(addresses):
    return len({a.replace(".", "") for a in addresses})
