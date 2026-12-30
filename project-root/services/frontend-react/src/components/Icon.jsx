const paths = {
  home: "M4 11.500 12 4l8 7.500V20h-5.500v-5.500h-5V20H4z",
  people: "M9 11a3.500 3.500 0 1 0 0-7 3.500 3.500 0 0 0 0 7ZM2.500 20c0-3.600 2.900-6 6.500-6s6.500 2.400 6.500 6M16 4.500a3.500 3.500 0 0 1 0 6.500M18 14.500c2.200.8 3.500 2.800 3.500 5.500",
  search: "M10.500 17a6.500 6.500 0 1 0 0-13 6.500 6.500 0 0 0 0 13ZM15.500 15.500 20.500 20.500",
  upload: "M12 15.500V4M7 8.500 12 3.500l5 5M4 15v5h16v-5",
  spark: "M12 3l2.200 6.800L21 12l-6.800 2.200L12 21l-2.200-6.800L3 12l6.800-2.200z",
  chart: "M5 20v-7M12 20V4M19 20v-11",
  mail: "M3.500 6h17v12.500h-17zM4 6.500l8 6.500 8-6.500",
  phone: "M5 4h4l1.500 4.500-2.200 1.600a12 12 0 0 0 5.600 5.600l1.600-2.200L20 15v4c0 .8-.7 1.500-1.500 1.500C10.500 20 4 13.500 3.500 5.500 3.500 4.700 4.200 4 5 4z",
  chat: "M4 20l1.300-4A8 8 0 1 1 8.500 19zM9 10.500h6M9 13.500h4",
  copy: "M9 9h11v11H9zM5 15H4V4h11v1",
  back: "M20 12H5M11 6l-6 6 6 6",
  briefcase: "M3.500 8h17v12h-17zM8.500 8V4.500h7V8M3.500 13h17",
  close: "M6 6l12 12M18 6 6 18",
  download: "M12 4v11.500M7 11l5 5 5-5M4 15.500V20h16v-4.500",
  link: "M10 14a4 4 0 0 0 5.700 0l3.500-3.500a4 4 0 0 0-5.700-5.700L12 6.300M14 10a4 4 0 0 0-5.700 0l-3.500 3.500a4 4 0 0 0 5.700 5.700L12 17.700",
  plus: "M12 5v14M5 12h14",
  edit: "M4 20l1-4.500L16.500 4 20 7.500 8.500 19z",
  trash: "M4 7h16M9 7V4h6v3M6.500 7l1 13h9l1-13",
  arrow: "M4 12h15M13 6l6 6-6 6",
  loader: "M12 3a9 9 0 1 0 9 9",
};

export default function Icon({ name, className = "" }) {
  return (
    <svg
      className={`icon ${className}`}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2.2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d={paths[name]} />
    </svg>
  );
}
