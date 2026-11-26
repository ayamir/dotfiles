import Foundation

let domain = "com.apple.Terminal" as CFString
let key = "Window Settings" as CFString
let source = URL(fileURLWithPath: CommandLine.arguments[1])
let newProfiles = try PropertyListSerialization.propertyList(
    from: Data(contentsOf: source), format: nil
) as! [String: [String: Any]]
var profiles = CFPreferencesCopyAppValue(key, domain) as? [String: [String: Any]] ?? [:]

for (name, colors) in newProfiles {
    let base = name == "Foxberry" ? "Clear Light" : "Clear Dark"
    profiles[name] = (profiles[name] ?? profiles[base] ?? [:]).merging(colors) { _, new in new }
}
CFPreferencesSetAppValue(key, profiles as CFDictionary, domain)
let style = UserDefaults.standard.string(forKey: "AppleInterfaceStyle")
let selected = (style == "Dark" ? "Nord" : "Foxberry") as CFString
CFPreferencesSetAppValue("Default Window Settings" as CFString, selected, domain)
CFPreferencesSetAppValue("Startup Window Settings" as CFString, selected, domain)
guard CFPreferencesAppSynchronize(domain) else {
    fatalError("Unable to save Terminal profiles")
}
