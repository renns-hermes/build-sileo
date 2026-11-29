import re

# Fix PackageListViewController.swift
with open('Sileo/UI/PackageListViewController/PackageListViewController.swift', 'r') as f:
    content = f.read()

# 1. Add instance variables after prevSearchText
content = content.replace(
    'private var prevSearchText: String?',
    '''private var prevSearchText: String?
    private var preservedSearchTextDuringProgrammaticDismiss: String?
    private var pendingPackageControllerAfterSearchDismiss: PackageActions?
    private var shouldPreserveSearchStateOnDismiss = false'''
)

# 2. Fix searchController setup
old_search_setup = '''        searchController.searchBar.delegate = self
        searchController.searchResultsUpdater = self
        searchController.obscuresBackgroundDuringPresentation = false
        searchController.hidesNavigationBarDuringPresentation = true'''

new_search_setup = '''        searchController.searchBar.delegate = self
        searchController.delegate = self
        searchController.searchResultsUpdater = self
        searchController.obscuresBackgroundDuringPresentation = false
        // Search results are rendered by this controller itself; hiding the navigation bar
        // during presentation causes the search bar to get lost after push/pop on iPad.
        searchController.hidesNavigationBarDuringPresentation = false'''

content = content.replace(old_search_setup, new_search_setup)

# 3. Replace navigationItem.searchController assignment
old_navitem = '''        self.navigationItem.hidesSearchBarWhenScrolling = false
        self.navigationItem.searchController = searchController'''
new_navitem = '''        ensureSearchControllerAttached()'''
content = content.replace(old_navitem, new_navitem)

# 4. Add ensureSearchControllerAttached() in viewWillAppear and viewDidAppear
old_viewwillappear = '''    override func viewWillAppear(_ animated: Bool) {
        super.viewWillAppear(animated)
        updateSileoColors()'''
new_viewwillappear = '''    override func viewWillAppear(_ animated: Bool) {
        super.viewWillAppear(animated)
        updateSileoColors()
        ensureSearchControllerAttached()'''
content = content.replace(old_viewwillappear, new_viewwillappear)

old_viewdidappear = '''    override func viewDidAppear(_ animated: Bool) {
        super.viewDidAppear(animated)
        self.navigationController?.navigationBar._hidesShadow = true'''
new_viewdidappear = '''    override func viewDidAppear(_ animated: Bool) {
        super.viewDidAppear(animated)
        self.navigationController?.navigationBar._hidesShadow = true
        ensureSearchControllerAttached()'''
content = content.replace(old_viewdidappear, new_viewdidappear)

# 5. Change tap recognizer target
old_tap = '''        let tapRecognizer = UITapGestureRecognizer(target: searchController.searchBar, action: #selector(UISearchBar.resignFirstResponder))'''
new_tap = '''        let tapRecognizer = UITapGestureRecognizer(target: self, action: #selector(dismissSearchControllerPreservingState))'''
content = content.replace(old_tap, new_tap)

# 6. Fix gestureRecognizer
old_gesture = '''    func gestureRecognizer(_ gestureRecognizer: UIGestureRecognizer, shouldReceive touch: UITouch) -> Bool {
        searchController.searchBar.isFirstResponder ?? false'''
new_gesture = '''    func gestureRecognizer(_ gestureRecognizer: UIGestureRecognizer, shouldReceive touch: UITouch) -> Bool {
        guard showSearchField, searchController.isActive || (searchController.searchBar.isFirstResponder ?? false) else {
            return false
        }

        var currentView: UIView? = touch.view
        while let view = currentView {
            if view is UICollectionViewCell || view is UICollectionReusableView || view is UIControl {
                return false
            }
            currentView = view.superview
        }
        return true'''
content = content.replace(old_gesture, new_gesture)

# 7. Fix collectionView didSelectItemAt
old_didselect = '''    func collectionView(_ collectionView: UICollectionView, didSelectItemAt indexPath: IndexPath) {
        collectionView.deselectItem(at: indexPath, animated: true)
        guard let pvc = self.controller(indexPath: indexPath) else { return }
        self.navigationController?.pushViewController(pvc, animated: true)'''
new_didselect = '''    func collectionView(_ collectionView: UICollectionView, didSelectItemAt indexPath: IndexPath) {
        collectionView.deselectItem(at: indexPath, animated: true)
        guard let pvc = self.controller(indexPath: indexPath) else { return }
        if showSearchField and searchController.isActive {
            pendingPackageControllerAfterSearchDismiss = pvc
            dismissSearchControllerPreservingState()
            return
        }
        searchController.searchBar.resignFirstResponder()
        self.navigationController?.pushViewController(pvc, animated: true)'''
content = content.replace(old_didselect, new_didselect)

# 8. Fix previewingContext commit
old_preview = '''    func previewingContext(_ previewingContext: UIViewControllerPreviewing, commit viewControllerToCommit: UIViewController) {
        self.navigationController?.pushViewController(viewControllerToCommit, animated: true)'''
new_preview = '''    func previewingContext(_ previewingContext: UIViewControllerPreviewing, commit viewControllerToCommit: UIViewController) {
        if showSearchField and searchController.isActive {
            pendingPackageControllerAfterSearchDismiss = viewControllerToCommit as? PackageActions
            dismissSearchControllerPreservingState()
            return
        }
        searchController.searchBar.resignFirstResponder()
        self.navigationController?.pushViewController(viewControllerToCommit, animated: true)'''
content = content.replace(old_preview, new_preview)

# 9. Fix searchBarCancelButtonClicked
old_cancel = '''    func searchBarCancelButtonClicked(_ searchBar: UISearchBar) {
        NSLog("SileoLog: searchBarCancelButtonClicked \(searchBar)")
        self.provisionalPackages.removeAll()'''
new_cancel = '''    func searchBarCancelButtonClicked(_ searchBar: UISearchBar) {
        NSLog("SileoLog: searchBarCancelButtonClicked \(searchBar)")
        if shouldPreserveSearchStateOnDismiss {
            return
        }
        self.provisionalPackages.removeAll()'''
content = content.replace(old_cancel, new_cancel)

# 10. Add searchBar.resignFirstResponder() after searchHistory.insert
old_history = '''                if UserDefaults.standard.bool(forKey: "ShowSearchHistory", fallback: true) {
                    searchHistory.insert(text, at: 0)
                }

                CanisterResolver.shared.fetch(text) { change in'''
new_history = '''                if UserDefaults.standard.bool(forKey: "ShowSearchHistory", fallback: true) {
                    searchHistory.insert(text, at: 0)
                }
                searchBar.resignFirstResponder()

                CanisterResolver.shared.fetch(text) { change in'''
content = content.replace(old_history, new_history)

# 11. Add UISearchControllerDelegate extension
old_searchbar_end = '''                }
            }
        }
    }
}

extension PackageListViewController: UISearchResultsUpdating {'''
new_searchbar_end = '''                }
            }
        }
    }
}

extension PackageListViewController: UISearchControllerDelegate {
    func didDismissSearchController(_ searchController: UISearchController) {
        ensureSearchControllerAttached()
        if shouldPreserveSearchStateOnDismiss {
            shouldPreserveSearchStateOnDismiss = false
            searchController.searchBar.text = preservedSearchTextDuringProgrammaticDismiss
            preservedSearchTextDuringProgrammaticDismiss = nil
            updateSearchResults(for: searchController)
        }
        if let pendingController = pendingPackageControllerAfterSearchDismiss {
            pendingPackageControllerAfterSearchDismiss = nil
            navigationController?.pushViewController(pendingController, animated: true)
        }
    }
}

extension PackageListViewController: UISearchResultsUpdating {'''
content = content.replace(old_searchbar_end, new_searchbar_end)

# 12. Fix updateSearchResultsForSearchController
old_update = '''        func handleResponse(_ response: UpdateType) {
            switch response {
            case .nothing: return'''
new_update = '''        if shouldPreserveSearchStateOnDismiss {
            if let preservedTextDuringDismiss = preservedSearchTextDuringProgrammaticDismiss,
               (searchController.searchBar.text ?? "").isEmpty {
                searchController.searchBar.text = preservedTextDuringDismiss
            }
            return
        }
        func handleResponse(_ response: UpdateType) {
            switch response {
            case .nothing: return'''
content = content.replace(old_update, new_update)

# 13. Add helper methods
old_trait = '''    override func traitCollectionDidChange(_ previousTraitCollection: UITraitCollection?) {
        updateSileoColors()'''
new_trait = '''    private func ensureSearchControllerAttached() {
        guard isViewLoaded else {
            return
        }
        if navigationItem.searchController !== searchController {
            navigationItem.searchController = searchController
        }
        navigationItem.hidesSearchBarWhenScrolling = false
    }

    @objc private func dismissSearchControllerPreservingState() {
        guard showSearchField else {
            return
        }
        let currentSearchText = searchController.searchBar.text
        guard searchController.isActive || (searchController.searchBar.isFirstResponder ?? false) else {
            searchController.searchBar.resignFirstResponder()
            ensureSearchControllerAttached()
            return
        }
        shouldPreserveSearchStateOnDismiss = true
        preservedSearchTextDuringProgrammaticDismiss = currentSearchText
        searchController.isActive = false
    }

    override func traitCollectionDidChange(_ previousTraitCollection: UITraitCollection?) {
        updateSileoColors()'''
content = content.replace(old_trait, new_trait)

with open('Sileo/UI/PackageListViewController/PackageListViewController.swift', 'w') as f:
    f.write(content)

print("PackageListViewController.swift patched")

# Fix TabBarController.swift
with open('Sileo/UI/TabBarController/TabBarController.swift', 'r') as f:
    content = f.read()

# Add resetStalePopupStateIfNeeded and handleApplicationDidBecomeActive
old_popup = '''        queue.setSpecific(key: popupQueueKey, value: popupQueueContext)
        return queue
    }()

    override func viewDidLoad() {'''
new_popup = '''        queue.setSpecific(key: popupQueueKey, value: popupQueueContext)
        return queue
    }()

    private func resetStalePopupStateIfNeeded() {
        guard popupIsPresented, popupBar.superview == nil else {
            return
        }
        NSLog("SileoLog: reset stale popupIsPresented state")
        popupIsPresented = false
    }

    @objc private func handleApplicationDidBecomeActive() {
        resetStalePopupStateIfNeeded()
        updatePopup(animated: false)
    }

    override func viewDidLoad() {'''
content = content.replace(old_popup, new_popup)

# Add NotificationCenter observer
old_viewdidload = '''    override func viewDidLoad() {
        super.viewDidLoad()
        
        delegate = self
        TabBarController.singleton = self'''
new_viewdidload = '''    override func viewDidLoad() {
        super.viewDidLoad()
        
        delegate = self
        TabBarController.singleton = self
        NotificationCenter.default.addObserver(self, selector: #selector(handleApplicationDidBecomeActive), name: UIApplication.didBecomeActiveNotification, object: nil)'''
content = content.replace(old_viewdidload, new_viewdidload)

with open('Sileo/UI/TabBarController/TabBarController.swift', 'w') as f:
    f.write(content)

print("TabBarController.swift patched")