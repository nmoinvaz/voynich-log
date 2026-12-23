def name(key):
    tag, section, seed = key
    return f"{tag} {section}" + (f" {seed}" if seed else "")
