// ===== SIDEBAR TOGGLE ===== 
document.addEventListener('DOMContentLoaded', function(){
  const menuBtn = document.getElementById('menuBtn');
  const closeBtn = document.getElementById('closeBtn');
  const sidebar = document.getElementById('sidebar');
  const overlay = document.getElementById('overlay');
  
  // Toggle sidebar on menu button click
  if(menuBtn){
    menuBtn.addEventListener('click', ()=>{
      sidebar.classList.toggle('open');
      overlay.classList.toggle('show');
    });
  }
  
  // Close sidebar on close button click
  if(closeBtn){
    closeBtn.addEventListener('click', ()=>{
      sidebar.classList.remove('open');
      overlay.classList.remove('show');
    });
  }
  
  // Close sidebar when overlay is clicked
  if(overlay){
    overlay.addEventListener('click', ()=>{
      sidebar.classList.remove('open');
      overlay.classList.remove('show');
    });
  }
});

// ===== HIGHLIGHT ACTIVE NAV LINK ===== 
document.addEventListener('DOMContentLoaded', function(){
  const navLinks = document.querySelectorAll('.nav-link');
  const currentPath = window.location.pathname;
  
  navLinks.forEach(link => {
    const href = link.getAttribute('href');
    if(href && currentPath.includes(href.split('/').filter(Boolean)[0])){
      link.classList.add('active');
    }
  });
});

// ===== SIDEBAR SEARCH ===== 
document.addEventListener('DOMContentLoaded', function(){
  const searchInput = document.getElementById('sidebarSearch');
  const navLinks = document.querySelectorAll('.nav-link');
  
  if(searchInput){
    searchInput.addEventListener('keyup', function(){
      const query = this.value.toLowerCase();
      
      navLinks.forEach(link => {
        const text = link.textContent.toLowerCase();
        if(text.includes(query)){
          link.parentElement.style.display = 'block';
        } else {
          link.parentElement.style.display = 'none';
        }
      });
    });
  }
});
