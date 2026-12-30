def real_mailboxes_count(addresses):
    mailboxes = set()
    for address in addresses:
        name, domain = address.split("@")
        name = name.split("+")[0].replace(".", "")
        mailboxes.add((name, domain))
    return len(mailboxes)
